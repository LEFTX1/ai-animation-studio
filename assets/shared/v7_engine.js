(function () {
  if (window.V7) return;

  function camFocus(focusX, focusY, scale, screenX = 960, screenY = 540) {
    const minX = 1920 - 1920 * scale;
    const minY = 1080 - 1080 * scale;
    const x = Math.min(0, Math.max(minX, Math.round(screenX - focusX * scale)));
    const y = Math.min(0, Math.max(minY, Math.round(screenY - focusY * scale)));
    return { x, y, scale };
  }

  function camPhoneFocus(centerY = 490, scale = 1.26) {
    return camFocus(271, centerY, scale, 480, 540);
  }

  function camClaudeComposer() {
    return camFocus(1213, 860, 1.36, 960, 660);
  }

  function camClaudeReply(centerY = 485, scale = 1.38) {
    return camFocus(1213, centerY, scale, 960, 540);
  }

  function getEl(elOrSel) {
    if (!elOrSel) return null;
    if (typeof elOrSel === "string") {
      return elOrSel.startsWith("#") ? document.getElementById(elOrSel.slice(1)) : document.querySelector(elOrSel);
    }
    return elOrSel;
  }

  // Deterministic display:none -> display:flex/block entrance so future turns occupy 0px!
  function revealEl(tl, elOrSel, at, opts = {}) {
    const dur = opts.dur !== undefined ? opts.dur : 0.28;
    const disp = opts.display || "flex";
    const slideY = opts.slideY !== undefined ? opts.slideY : 10;
    const node = getEl(elOrSel);
    const tag = opts.eventTag || (typeof elOrSel === "string" ? elOrSel : (node && node.id) || "");

    if (node) {
      node.style.display = "none";
      node.style.opacity = "0";
      node.style.transform = `translateY(${slideY}px)`;
    }

    tl.to(
      { r: 0, _revealTag: tag },
      {
        r: 1,
        duration: dur,
        ease: "power2.out",
        onUpdate: function () {
          if (!node) return;
          const pr = this.progress();
          if (pr <= 0.002) {
            node.style.display = "none";
            node.style.opacity = "0";
            node.style.transform = `translateY(${slideY}px)`;
          } else {
            node.style.display = disp;
            node.style.opacity = pr.toFixed(3);
            node.style.transform = `translateY(${((1 - pr) * slideY).toFixed(1)}px)`;
          }
        },
      },
      at
    );
    return at + dur;
  }

  function buildPinyinSchedule(segments, charDur, commitPause, backspacePause) {
    const entries = [];
    let t = 0;
    let committed = "";
    const pushEntry = (dur, state) => {
      const start = t;
      t += dur;
      entries.push({ start, end: t, ...state });
    };

    for (const seg of segments) {
      if (seg.raw !== undefined) {
        const str = seg.raw;
        for (let i = 1; i <= str.length; i++) {
          committed += str[i - 1];
          pushEntry(charDur * 0.9, { committed, preedit: "", pyText: "", cands: null, highlight: false });
        }
        continue;
      }
      if (seg.backspace !== undefined) {
        const pause = seg.pause !== undefined ? seg.pause : backspacePause;
        pushEntry(pause, { committed, preedit: "", pyText: "", cands: null, highlight: false });
        for (let i = 0; i < seg.backspace; i++) {
          committed = committed.slice(0, -1);
          pushEntry(charDur * 1.35, { committed, preedit: "", pyText: "", cands: null, highlight: false });
        }
        continue;
      }

      const rawPy = seg.py || "";
      const totalSyllables = rawPy.split("'").length;
      const baseCands = seg.cands || ["1." + seg.commit];
      const steps = [];
      for (let i = 1; i <= rawPy.length; i++) {
        if (rawPy[i - 1] === "'") continue;
        const sub = rawPy.slice(0, i);
        const enteredSyllables = sub.split("'").length;
        let stepCands = baseCands;
        if (enteredSyllables < totalSyllables) {
          const seen = new Set();
          stepCands = [];
          for (const item of baseCands) {
            const dot = item.indexOf(".");
            const word = dot !== -1 ? item.slice(dot + 1) : item;
            const shortW = word.slice(0, enteredSyllables);
            if (shortW && !seen.has(shortW)) {
              seen.add(shortW);
              stepCands.push(`${stepCands.length + 1}.${shortW}`);
            }
          }
        }
        steps.push({ p: sub, c: stepCands });
      }

      for (let i = 0; i < steps.length; i++) {
        const st = steps[i];
        const isLast = i === steps.length - 1;
        pushEntry(charDur, {
          committed,
          preedit: st.p,
          pyText: st.p,
          cands: st.c || baseCands,
          highlight: isLast && commitPause > 0,
        });
      }
      if (commitPause > 0 && steps.length > 0) {
        const lastStep = steps[steps.length - 1];
        pushEntry(commitPause, {
          committed,
          preedit: lastStep.p,
          pyText: lastStep.p,
          cands: lastStep.c || baseCands,
          highlight: true,
        });
      }
      committed += seg.commit;
      pushEntry(charDur * 0.55, { committed, preedit: "", pyText: "", cands: null, highlight: false });
    }

    return { entries, totalDur: Math.max(0.1, t), fullText: committed };
  }

  // Pixel-exact DOM-measured Sogou IME positioning (zero %18 snapping, zero zoom drift, auto-lifts for multi-line & chips!)
  function positionSogouIme(imeEl, typedEl, caretEl, baseLeft, maxLeft, charW, committedLen) {
    if (!imeEl || imeEl.style.opacity === "0") return;
    const imeParent = imeEl.offsetParent || imeEl.parentElement;
    if (imeParent && typeof imeParent.getBoundingClientRect === "function") {
      const parentRect = imeParent.getBoundingClientRect();
      const parentW = imeParent.offsetWidth || parentRect.width || 1;
      const parentH = imeParent.offsetHeight || parentRect.height || 1;
      const scaleX = parentRect.width > 0 ? parentRect.width / parentW : 1;

      let anchorRect = null;
      const preEl = typedEl && typeof typedEl.querySelector === "function" ? typedEl.querySelector(".ime-preedit") : null;
      if (preEl && typeof preEl.getClientRects === "function") {
        const rects = preEl.getClientRects();
        if (rects && rects.length > 0) {
          anchorRect = rects[rects.length - 1];
        }
      }
      if (!anchorRect && caretEl && typeof caretEl.getBoundingClientRect === "function") {
        const cr = caretEl.getBoundingClientRect();
        if (cr && (cr.width > 0 || cr.height > 0)) anchorRect = cr;
      }

      if (anchorRect && parentRect.width > 0) {
        const rawLeft = (anchorRect.left - parentRect.left) / scaleX;
        const imeW = imeEl.offsetWidth || 242;
        const minLeft = Math.max(8, baseLeft);
        const maxAvailLeft = Math.max(minLeft, parentW - imeW - 10);
        const clampedLeft = Math.max(minLeft, Math.min(maxAvailLeft, rawLeft));
        const newLeft = clampedLeft.toFixed(1) + "px";
        if (imeEl.style.left !== newLeft) imeEl.style.left = newLeft;
      }

      const newBottom = (parentH + 6).toFixed(1) + "px";
      if (imeEl.style.bottom !== newBottom) imeEl.style.bottom = newBottom;
    } else {
      const offsetLeft = Math.min(maxLeft, baseLeft + (committedLen || 0) * charW) + "px";
      if (imeEl.style.left !== offsetLeft) imeEl.style.left = offsetLeft;
    }
  }

  function addPinyinTyping(tl, opts) {
    const charDur = opts.charDur || 0.045;
    const commitPause = opts.commitPause || 0.055;
    const backspacePause = opts.backspacePause || 0.22;
    const baseLeft = opts.baseLeft !== undefined ? opts.baseLeft : 14;
    const maxLeft = opts.maxLeft !== undefined ? opts.maxLeft : 320;
    const charW = opts.charWidth || 12;

    const { entries, totalDur, fullText } = buildPinyinSchedule(opts.segments, charDur, commitPause, backspacePause);

    const typedEl = opts.typedEl;
    const phEl = opts.placeholderEl || null;
    const imeEl = opts.imeEl;
    const pyEl = opts.pyEl;
    const candsEl = opts.candsEl;
    const caretEl = opts.caretEl;

    if (imeEl) {
      if (!tl._imeAnchors) tl._imeAnchors = [];
      if (!tl._imeAnchors.some((a) => a.imeEl === imeEl)) {
        tl._imeAnchors.push({ imeEl, typedEl, caretEl, baseLeft, maxLeft, charW });
      }
    }

    const renderState = (st) => {
      if (phEl) phEl.style.display = "none";
      if (st.preedit) {
        typedEl.innerHTML = st.committed + '<span class="ime-preedit">' + st.preedit + "</span>";
      } else {
        typedEl.textContent = st.committed;
      }
      if (typedEl && typedEl.parentElement && typedEl.parentElement.scrollHeight !== undefined) {
        typedEl.parentElement.scrollTop = typedEl.parentElement.scrollHeight;
      }
      if (imeEl && pyEl && candsEl) {
        if (st.cands && st.pyText) {
          imeEl.style.opacity = "1";
          pyEl.textContent = st.pyText;
          candsEl.innerHTML = st.cands
            .map((item, idx) => (idx === 0 ? '<span class="sel">' + item + "</span>" : "<span>" + item + "</span>"))
            .join("");
          positionSogouIme(imeEl, typedEl, caretEl, baseLeft, maxLeft, charW, st.committed.length);
        } else {
          imeEl.style.opacity = "0";
        }
      }
    };

    if (caretEl) tl.to(caretEl, { opacity: 1, duration: 0.08 }, opts.start);

    let lastTypingKey = null;
    tl.to(
      { p: 0 },
      {
        p: 1,
        duration: totalDur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          if (pr <= 0.001) {
            if (lastTypingKey === "empty") return;
            lastTypingKey = "empty";
            if (typedEl.textContent !== "") typedEl.textContent = "";
            if (phEl && phEl.style.display !== "inline") phEl.style.display = "inline";
            if (imeEl && imeEl.style.opacity !== "0") imeEl.style.opacity = "0";
            return;
          }
          if (pr >= 0.998) {
            if (lastTypingKey === "done") return;
            lastTypingKey = "done";
            if (phEl && phEl.style.display !== "none") phEl.style.display = "none";
            if (typedEl.textContent !== fullText) typedEl.textContent = fullText;
            if (imeEl && imeEl.style.opacity !== "0") imeEl.style.opacity = "0";
            if (typedEl && typedEl.parentElement && typedEl.parentElement.scrollHeight !== undefined) {
              typedEl.parentElement.scrollTop = typedEl.parentElement.scrollHeight;
            }
            return;
          }
          const curT = pr * totalDur;
          let lo = 0;
          let hi = entries.length - 1;
          let idx = 0;
          while (lo <= hi) {
            const mid = (lo + hi) >> 1;
            if (entries[mid].start <= curT) {
              idx = mid;
              lo = mid + 1;
            } else {
              hi = mid - 1;
            }
          }
          if (lastTypingKey === idx) return;
          lastTypingKey = idx;
          renderState(entries[idx]);
        },
      },
      opts.start + 0.04
    );

    const endTime = opts.start + 0.04 + totalDur;
    if (imeEl) tl.to(imeEl, { opacity: 0, duration: 0.08 }, endTime);
    return { endTime, end: endTime, fullText };
  }

  // Realistic human workflow: drag-select Claude's quoted sentence -> Ctrl+C -> click Echo input -> Ctrl+V paste!
  function addCopyPasteToPhone(tl, opts) {
    const start = opts.start;
    const text = opts.text;
    const quoteElOrSel = opts.quoteEl;
    const cursor = opts.cursor;
    const typedEl = opts.typedEl;
    const phEl = opts.placeholderEl || null;
    const caretEl = opts.caretEl || null;
    const pillEl = getEl(opts.pillEl);
    const camEl = opts.camEl;
    const dragStartX = opts.dragStartX !== undefined ? opts.dragStartX : 635;
    const dragEndX = opts.dragEndX !== undefined ? opts.dragEndX : 1490;
    const dragY = opts.dragY !== undefined ? opts.dragY : 740;
    const inputX = opts.inputX !== undefined ? opts.inputX : 270;
    const inputY = opts.inputY !== undefined ? opts.inputY : 819;

    // Pull to full desktop so viewer cleanly sees BOTH Claude's quote and the phone!
    if (camEl) {
      tl.to(camEl, { x: 0, y: 0, scale: 1, duration: 0.48, ease: "power2.inOut" }, start);
    }

    // 1. Move cursor to start of Claude's quoted line
    const aimEnd = cursor.moveTo(tl, dragStartX, dragY, start + 0.14, { duration: 0.48 });

    // 2. Smooth horizontal drag-select across the quote with live Windows blue highlight sweep
    const selDur = 0.62;
    const dragEnd = cursor.moveTo(tl, dragEndX, dragY, aimEnd + 0.06, {
      duration: selDur,
      bow: 0,
      noOvershoot: true,
      easeMode: "power2.inOut",
    });

    tl.to(
      { sel: 0 },
      {
        sel: 1,
        duration: selDur,
        ease: "power2.inOut",
        onUpdate: function () {
          const q = getEl(quoteElOrSel);
          if (!q) return;
          const pct = Math.round(this.progress() * 100) + "% 100%";
          if (q.style.backgroundSize !== pct) {
            q.style.backgroundSize = pct;
          }
        },
      },
      aimEnd + 0.06
    );

    // 3. Ctrl+C subtle floating keycap pill near cursor
    const copyAt = dragEnd + 0.08;
    if (pillEl) {
      let lastPillState = "";
      tl.to(
        { cp: 0 },
        {
          cp: 1,
          duration: 0.72,
          ease: "none",
          onUpdate: function () {
            const p = this.progress();
            const show = p > 0.02 && p < 0.96;
            const key = show ? "C1" : "C0";
            if (key === lastPillState) return;
            lastPillState = key;
            if (show) {
              pillEl.textContent = "Ctrl + C · 已复制";
              pillEl.style.transform = `translate3d(${Math.min(1680, dragEndX - 60)}px, ${Math.max(40, dragY - 54)}px, 0)`;
              pillEl.style.opacity = "1";
            } else {
              pillEl.style.opacity = "0";
            }
          },
        },
        copyAt
      );
    }

    // 4. Cursor arcs across to Echo phone input box -> clear highlight -> Ctrl+V paste!
    const toPhoneEnd = cursor.moveTo(tl, inputX, inputY, copyAt + 0.36, { duration: 0.52 });
    const pasteAt = toPhoneEnd + 0.1;

    tl.to(
      { ps: 0 },
      {
        ps: 1,
        duration: 0.68,
        ease: "none",
        onUpdate: function () {
          const p = this.progress();
          const q = getEl(quoteElOrSel);
          const pasted = p >= 0.12;
          if (pasted) {
            if (q && q.style.backgroundSize !== "0% 100%") q.style.backgroundSize = "0% 100%";
            if (phEl && phEl.style.display !== "none") phEl.style.display = "none";
            if (typedEl && typedEl.textContent !== text) {
              typedEl.textContent = text;
              if (typedEl.parentElement && typedEl.parentElement.scrollHeight !== undefined) {
                typedEl.parentElement.scrollTop = typedEl.parentElement.scrollHeight;
              }
            }
            if (caretEl && caretEl.style.opacity !== "1") caretEl.style.opacity = "1";
          } else {
            if (typedEl && typedEl.textContent !== "") typedEl.textContent = "";
            if (caretEl && caretEl.style.opacity !== "0") caretEl.style.opacity = "0";
          }
          if (pillEl) {
            const showP = p >= 0.12 && p <= 0.92;
            const targetOp = showP ? "1" : "0";
            if (pillEl.style.opacity !== targetOp) {
              if (showP) {
                pillEl.textContent = "Ctrl + V · 已粘贴";
                pillEl.style.transform = `translate3d(${inputX - 50}px, ${inputY - 96}px, 0)`;
              }
              pillEl.style.opacity = targetOp;
            }
          }
        },
      },
      pasteAt
    );

    return { endTime: pasteAt + 0.72, fullText: text };
  }

  // 100% Seek-Safe Human-Hand Curved Bezier Cursor Controller (single deterministic schedule across entire film!)
  function createCursor(curElOrSel, initX = 900, initY = 420) {
    const node = getEl(curElOrSel);
    let curX = initX;
    let curY = initY;
    let moveCount = 0;
    const segments = [];

    if (node) {
      node.style.transform = `translate3d(${initX}px, ${initY}px, 0)`;
    }

    function moveTo(tl, targetX, targetY, at, opts = {}) {
      const x0 = curX;
      const y0 = curY;
      const dx = targetX - x0;
      const dy = targetY - y0;
      const dist = Math.hypot(dx, dy);
      if (dist < 2) {
        return at;
      }

      const dur = opts.duration || Math.max(0.28, Math.min(0.84, 0.24 + Math.pow(dist / 1200, 0.65) * 0.56));
      moveCount++;

      const nx = -dy / dist;
      const ny = dx / dist;
      const dirSign = opts.arcSign !== undefined ? opts.arcSign : (moveCount % 2 === 0 ? 1 : -1);
      const bow = opts.bow !== undefined ? opts.bow : Math.min(84, Math.max(20, dist * 0.14)) * dirSign;

      const c1x = x0 + dx * 0.28 + nx * bow * 1.05;
      const c1y = y0 + dy * 0.28 + ny * bow * 1.05;
      const c2x = x0 + dx * 0.78 + nx * bow * 0.35;
      const c2y = y0 + dy * 0.78 + ny * bow * 0.35;

      const overshoot = opts.noOvershoot || dist < 240 ? 0 : Math.min(5.5, dist * 0.006);
      const ux = dx / dist;
      const uy = dy / dist;
      const drift = opts.easeMode === "power2.inOut" || dist < 80 ? 0 : Math.min(2.4, dist * 0.0028);
      const phase = (moveCount * 1.6180339) % (Math.PI * 2);

      segments.push({
        start: at,
        end: at + dur,
        x0,
        y0,
        tx: targetX,
        ty: targetY,
        c1x,
        c1y,
        c2x,
        c2y,
        ux,
        uy,
        nx,
        ny,
        overshoot,
        drift,
        phase,
        easeMode: opts.easeMode || "human",
        dragNode: opts.dragEl ? getEl(opts.dragEl) : null,
        dragOffX: opts.dragOffX !== undefined ? opts.dragOffX : -58,
        dragOffY: opts.dragOffY !== undefined ? opts.dragOffY : -44,
        dragScaleFrom: opts.dragScaleFrom || 1.0,
        dragScaleTo: opts.dragScaleTo || 0.66,
      });

      curX = targetX;
      curY = targetY;
      return at + dur;
    }

    function bind(tl, totalDur) {
      segments.sort((a, b) => a.start - b.start);
      let lastCursorTransform = "";
      tl.to(
        { _curMaster: 0 },
        {
          _curMaster: 1,
          duration: totalDur,
          ease: "none",
          onUpdate: function () {
            const curT = this.progress() * totalDur;
            let px = initX;
            let py = initY;
            let activeDrag = null;

            for (let i = 0; i < segments.length; i++) {
              const seg = segments[i];
              if (curT < seg.start) break;
              if (curT >= seg.end) {
                px = seg.tx;
                py = seg.ty;
                continue;
              }
              const raw = (curT - seg.start) / (seg.end - seg.start);
              let tc;
              if (seg.easeMode === "power2.inOut") {
                // Exact GSAP power2.inOut match so slider/pan drags stay pixel-locked to controls
                tc = raw < 0.5 ? 2 * raw * raw : 1 - 2 * (1 - raw) * (1 - raw);
              } else {
                // C-infinity smooth asymmetric Fitts's-law minimum-jerk wrist curve (peak speed ~37%, soft aim settle)
                const w = Math.pow(raw, 0.78);
                tc = w * w * w * (10 - 15 * w + 6 * w * w);
              }
              tc = Math.max(0, Math.min(1, tc));
              const inv = 1 - tc;

              px =
                inv * inv * inv * seg.x0 +
                3 * inv * inv * tc * seg.c1x +
                3 * inv * tc * tc * seg.c2x +
                tc * tc * tc * seg.tx;
              py =
                inv * inv * inv * seg.y0 +
                3 * inv * inv * tc * seg.c1y +
                3 * inv * tc * tc * seg.c2y +
                tc * tc * tc * seg.ty;

              if (seg.drift > 0) {
                const env = Math.sin(raw * Math.PI);
                const wobble = Math.sin(raw * Math.PI * 2 + seg.phase) * seg.drift * env;
                px += seg.nx * wobble;
                py += seg.ny * wobble;
              }

              if (seg.overshoot > 0 && raw > 0.72) {
                const s = (raw - 0.72) / 0.28;
                const bump = Math.sin(s * Math.PI) * (1 - s * 0.5) * seg.overshoot;
                px += seg.ux * bump;
                py += seg.uy * bump;
              }

              if (seg.dragNode) {
                const sc = seg.dragScaleFrom + (seg.dragScaleTo - seg.dragScaleFrom) * tc;
                activeDrag = { node: seg.dragNode, px: px + seg.dragOffX, py: py + seg.dragOffY, sc };
              }
              break;
            }

            if (node) {
              const tf = `translate3d(${px.toFixed(1)}px, ${py.toFixed(1)}px, 0)`;
              if (tf !== lastCursorTransform) {
                lastCursorTransform = tf;
                node.style.transform = tf;
              }
            }
            // Hide any inactive drag ghosts cleanly and position the active drag ghost (dirty-checked!)
            for (let i = 0; i < segments.length; i++) {
              const dn = segments[i].dragNode;
              if (!dn) continue;
              if (activeDrag && activeDrag.node === dn) {
                const dtf = `translate3d(${activeDrag.px.toFixed(1)}px, ${activeDrag.py.toFixed(1)}px, 0) scale(${activeDrag.sc.toFixed(3)})`;
                if (dn.style.opacity !== "0.94") dn.style.opacity = "0.94";
                if (dn.style.transform !== dtf) dn.style.transform = dtf;
              } else {
                if (dn.style.opacity !== "0") dn.style.opacity = "0";
              }
            }
          },
        },
        0
      );
    }

    return {
      moveTo,
      bind,
      get pos() {
        return { x: curX, y: curY };
      },
    };
  }

  function addSendClick(tl, opts) {
    const start = opts.start;
    let clickTime = start + (opts.moveDur || 0.34);
    if (opts.cursor) {
      clickTime = opts.cursor.moveTo(tl, opts.btnX, opts.btnY, start, { duration: opts.moveDur });
    } else if (opts.curEl) {
      tl.to(opts.curEl, { x: opts.btnX, y: opts.btnY, duration: opts.moveDur || 0.32, ease: "power3.out" }, start);
    }
    if (opts.sendBtnEl) {
      tl.to(opts.sendBtnEl, { scale: 0.88, duration: 0.07, yoyo: true, repeat: 1 }, clickTime);
    }
    tl.to(
      { s: 0, _sendClick: opts.sendTag || "send" },
      {
        s: 1,
        duration: 0.06,
        onUpdate: function () {
          const clicked = this.progress() >= 0.5;
          if (opts.typedEl) opts.typedEl.textContent = clicked ? "" : opts.fullText;
          if (opts.placeholderEl) opts.placeholderEl.style.display = clicked ? "inline" : "none";
          if (opts.caretEl) opts.caretEl.style.opacity = clicked ? "0" : "1";
          if (opts.chipEl) opts.chipEl.style.display = clicked ? "none" : "inline-flex";
        },
      },
      clickTime + 0.03
    );
    return clickTime + 0.1;
  }

  function addSendReset(tl, at, opts) {
    const btn = getEl(opts.btnEl || opts.sendBtnEl);
    const typed = getEl(opts.typedEl);
    const ph = getEl(opts.placeholderEl);
    const caret = getEl(opts.caretEl);
    const fullText = opts.fullText !== undefined ? opts.fullText : null;
    if (btn) {
      tl.to(btn, { scale: 0.88, duration: 0.07, yoyo: true, repeat: 1 }, at);
    }
    tl.to(
      { s: 0, _sendClick: opts.eventTag || opts.sendTag || "send" },
      {
        s: 1,
        duration: 0.06,
        onUpdate: function () {
          const clicked = this.progress() >= 0.5;
          if (clicked) {
            if (typed) typed.textContent = "";
            if (ph) ph.style.display = "inline";
            if (caret) caret.style.opacity = "0";
          } else if (fullText !== null) {
            if (typed) typed.textContent = fullText;
            if (ph) ph.style.display = "none";
            if (caret) caret.style.opacity = "1";
          }
        },
      },
      at + 0.02
    );
    return at + 0.08;
  }

  // Compact reference-style thinking pill ONLY ("正在思考 · 1.2s" -> "已思考 2 秒 ›")
  function addClaudeThinkPill(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 1.65;
    const finalSecs = opts.finalSecs || Math.max(2, Math.round(dur));
    const finalLabel = opts.finalLabel || opts.doneText || `已思考 ${finalSecs} 秒 ›`;
    const pillNode = getEl(opts.pillEl || opts.boxEl);
    const starEl = getEl(opts.starEl);
    const topStarEl = getEl(opts.topStarEl);
    const labelEl = getEl(opts.labelEl);

    if (pillNode) {
      pillNode.style.display = "none";
      pillNode.style.opacity = "0";
    }
    if (topStarEl) tl.to(topStarEl, { rotation: "+=360", duration: dur, ease: "power1.inOut" }, start);
    if (starEl) tl.to(starEl, { rotation: "+=360", duration: dur, ease: "power1.inOut" }, start);

    tl.to(
      { tp: 0 },
      {
        tp: 1,
        duration: dur + 0.16,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const curT = pr * (dur + 0.16);
          if (pr <= 0.002) {
            if (pillNode) {
              pillNode.style.display = "none";
              pillNode.style.opacity = "0";
              pillNode.classList.remove("active");
            }
            if (labelEl) labelEl.textContent = "正在思考…";
            return;
          }
          if (pillNode) {
            pillNode.style.display = "inline-flex";
            pillNode.style.opacity = Math.min(1, pr * 14).toFixed(3);
          }
          if (curT >= dur) {
            if (pillNode) pillNode.classList.remove("active");
            if (labelEl) labelEl.textContent = finalLabel;
          } else {
            if (pillNode) pillNode.classList.add("active");
            if (labelEl) labelEl.textContent = `正在思考 · ${Math.max(0.1, curT).toFixed(1)}s`;
          }
        },
      },
      start
    );
    return start + dur + 0.18;
  }

  // Authentic 3-stage AI Forensic Vision Pipeline:
  // Stage 1: Full-frame de-rain & low-light denoise across the ENTIRE wide photo
  // Stage 2: Auto-detect readable text landmark ROI -> smooth optical zoom onto rooftop LED billboard
  // Stage 3: Fine blind PSF deconvolution pass + OCR date/schedule lock!
  function addLedSuperResProcess(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 6.4;
    const card = getEl(opts.cardEl);
    const fullImg = getEl(opts.fullImgEl);
    const fullCleanWrap = getEl(opts.fullCleanWrapEl);
    const fullCleanImg = getEl(opts.fullCleanImgEl);
    const roiBox = getEl(opts.roiBoxEl);
    const rawLayer = getEl(opts.rawLayerEl);
    const sharpWrap = getEl(opts.sharpWrapEl);
    const sharpImg = getEl(opts.sharpImgEl);
    const wiper = getEl(opts.wiperEl);
    const ocrSvg = getEl(opts.ocrSvgEl);
    const hudPhase = getEl(opts.hudPhaseEl);
    const hudMetric = getEl(opts.hudMetricEl);

    if (card) {
      card.style.display = "none";
      card.style.opacity = "0";
    }

    tl.to(
      { lp: 0 },
      {
        lp: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          if (pr <= 0.002) {
            if (card) {
              card.style.display = "none";
              card.style.opacity = "0";
            }
            if (fullImg) fullImg.style.transform = "scale(1)";
            if (fullCleanWrap) {
              fullCleanWrap.style.opacity = "0";
              fullCleanWrap.style.clipPath = "inset(0 100% 0 0)";
            }
            if (fullCleanImg) fullCleanImg.style.transform = "scale(1)";
            if (roiBox) roiBox.style.opacity = "0";
            if (rawLayer) rawLayer.style.opacity = "0";
            if (sharpWrap) {
              sharpWrap.style.opacity = "0";
              sharpWrap.style.clipPath = "inset(0 100% 0 0)";
            }
            if (wiper) wiper.style.opacity = "0";
            if (ocrSvg) ocrSvg.style.opacity = "0";
            return;
          }

          if (card) {
            card.style.display = "flex";
            card.style.opacity = Math.min(1, pr * 18).toFixed(3);
          }

          // Stage 1 (0.00 -> 0.34): Full-frame de-rain & low-light denoise across ENTIRE wide photo!
          if (pr < 0.34) {
            const u = pr / 0.34;
            const wEase = u < 0.5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u);
            const pct = wEase * 100;
            const snr = (1.2 + wEase * 7.2).toFixed(1);
            if (fullImg) fullImg.style.transform = "scale(1)";
            if (fullCleanWrap) {
              fullCleanWrap.style.opacity = "1";
              fullCleanWrap.style.clipPath = `inset(0 ${(100 - pct).toFixed(1)}% 0 0)`;
            }
            if (fullCleanImg) fullCleanImg.style.transform = "scale(1)";
            if (wiper) {
              wiper.style.opacity = u < 0.94 ? "1" : ((1 - u) / 0.06).toFixed(3);
              wiper.style.left = `${pct.toFixed(1)}%`;
            }
            if (roiBox) roiBox.style.opacity = "0";
            if (rawLayer) rawLayer.style.opacity = "0";
            if (sharpWrap) {
              sharpWrap.style.opacity = "0";
              sharpWrap.style.clipPath = "inset(0 100% 0 0)";
            }
            if (ocrSvg) ocrSvg.style.opacity = "0";
            if (hudPhase) hudPhase.textContent = "STAGE 1/3 · 全图去雨雾与低照度降噪";
            if (hudMetric) hudMetric.textContent = `全幅去噪 ${Math.round(pct)}% · 全局 SNR +${snr} dB`;
            return;
          }

          // Stage 2 (0.34 -> 0.64): Auto-detect sole text landmark -> smooth optical zoom onto rooftop LED!
          if (pr < 0.64) {
            const u = (pr - 0.34) / 0.30;
            const roiIn = Math.min(1, u * 3.8);
            const zoomU = Math.max(0, (u - 0.32) / 0.68);
            const zEase = zoomU * zoomU * (3 - 2 * zoomU);
            const sc = 1.0 + zEase * 2.15;
            if (fullImg) fullImg.style.transform = `scale(${sc.toFixed(3)})`;
            if (fullCleanWrap) {
              fullCleanWrap.style.opacity = "1";
              fullCleanWrap.style.clipPath = "inset(0 0% 0 0)";
            }
            if (fullCleanImg) fullCleanImg.style.transform = `scale(${sc.toFixed(3)})`;
            if (roiBox) {
              roiBox.style.opacity = (roiIn * (1 - zEase * 0.92)).toFixed(3);
              roiBox.style.transform = `scale(${(1 + zEase * 1.4).toFixed(3)})`;
            }
            if (rawLayer) rawLayer.style.opacity = Math.max(0, (zoomU - 0.72) / 0.28).toFixed(3);
            if (sharpWrap) {
              sharpWrap.style.opacity = "0";
              sharpWrap.style.clipPath = "inset(0 100% 0 0)";
            }
            if (wiper) wiper.style.opacity = "0";
            if (ocrSvg) ocrSvg.style.opacity = "0";
            if (hudPhase) hudPhase.textContent = zoomU < 0.05 ? "STAGE 2/3 · 检出全图唯一含字地标：楼顶大屏" : "STAGE 2/3 · 光学放大至楼顶电子屏区域";
            if (hudMetric) hudMetric.textContent = `光学变焦 ${sc.toFixed(1)}× · 锁定大屏文字 ROI`;
            return;
          }

          // Stage 3 (0.64 -> 1.00): Fine PSF blind deconvolution on zoomed billboard + OCR schedule lock!
          const u = (pr - 0.64) / 0.36;
          if (fullCleanWrap) {
            fullCleanWrap.style.opacity = "1";
            fullCleanWrap.style.clipPath = "inset(0 0% 0 0)";
          }
          if (roiBox) roiBox.style.opacity = "0";
          if (rawLayer) rawLayer.style.opacity = "1";

          if (u < 0.58) {
            const du = u / 0.58;
            const wEase = du < 0.5 ? 2 * du * du : 1 - 2 * (1 - du) * (1 - du);
            const pct = wEase * 100;
            const blurPx = 0.35 + Math.max(0, (1 - Math.min(1, du * 1.15)) * 3.85);
            const iter = Math.min(48, Math.max(1, Math.round(du * 48)));
            const snr = (8.4 + wEase * 6.4).toFixed(1);
            if (sharpWrap) {
              sharpWrap.style.opacity = "1";
              sharpWrap.style.clipPath = `inset(0 ${(100 - pct).toFixed(1)}% 0 0)`;
            }
            if (sharpImg) sharpImg.style.filter = `blur(${blurPx.toFixed(2)}px)`;
            if (wiper) {
              wiper.style.opacity = du < 0.94 ? "1" : ((1 - du) / 0.06).toFixed(3);
              wiper.style.left = `${pct.toFixed(1)}%`;
            }
            if (ocrSvg) ocrSvg.style.opacity = "0";
            if (hudPhase) hudPhase.textContent = `STAGE 3/3 · 大屏盲反卷积 PSF 精修 (#${iter}/48)`;
            if (hudMetric) hudMetric.textContent = `局部 SNR +${snr} dB · 字迹收敛 ${Math.round(wEase * 100)}%`;
            return;
          }

          const ou = (u - 0.58) / 0.42;
          const conf = 62 + Math.min(1, ou * 1.45) * 32.6;
          if (sharpWrap) {
            sharpWrap.style.opacity = "1";
            sharpWrap.style.clipPath = "inset(0 0% 0 0)";
          }
          if (sharpImg) sharpImg.style.filter = "blur(0.35px)";
          if (wiper) wiper.style.opacity = "0";
          if (ocrSvg) ocrSvg.style.opacity = Math.min(1, ou * 2.4).toFixed(3);
          if (hudPhase) hudPhase.textContent = "STAGE 3/3 · 大屏排期字样提取完成";
          if (hudMetric) hudMetric.textContent = `识别「明日 5.17 / 5.17 公映 · 2023.05」· ${conf.toFixed(1)}%`;
        },
      },
      start
    );
    return start + dur;
  }

  // Live 3-phase 7391 Physical Forensics Workbench (3D geometry + refraction loupe -> warm ELA -> PRNU wave lock)
  function addForensicProcess(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 6.2;
    const card = getEl(opts.cardEl);
    const svgPersp = getEl(opts.svgPerspEl);
    const svgRay1 = getEl(opts.svgRay1El);
    const svgRay2 = getEl(opts.svgRay2El);
    const svgBase = getEl(opts.svgBaseEl);
    const svgLabels = getEl(opts.svgLabelsEl);
    const elaWrap = getEl(opts.elaWrapEl);
    const elaBeam = getEl(opts.elaBeamEl);
    const prnuWave2 = getEl(opts.prnuWave2El);
    const prnuScore = getEl(opts.prnuScoreEl);
    const hudPhase = getEl(opts.hudPhaseEl);
    const hudMetric = getEl(opts.hudMetricEl);
    const m1Val = getEl(opts.m1ValEl);
    const m2Val = getEl(opts.m2ValEl);
    const m3Val = getEl(opts.m3ValEl);
    const m1Box = getEl(opts.m1BoxEl);
    const m2Box = getEl(opts.m2BoxEl);
    const m3Box = getEl(opts.m3BoxEl);

    if (card) {
      card.style.display = "none";
      card.style.opacity = "0";
    }

    tl.to(
      { fp: 0 },
      {
        fp: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          if (pr <= 0.002) {
            if (card) {
              card.style.display = "none";
              card.style.opacity = "0";
            }
            if (svgPersp) svgPersp.style.opacity = "0";
            if (svgBase) svgBase.style.strokeDashoffset = "520";
            if (svgRay1) svgRay1.style.strokeDashoffset = "420";
            if (svgRay2) svgRay2.style.strokeDashoffset = "420";
            if (svgLabels) svgLabels.style.opacity = "0";
            if (elaWrap) {
              elaWrap.style.opacity = "0";
              elaWrap.style.clipPath = "inset(0 100% 0 0)";
            }
            if (elaBeam) elaBeam.style.opacity = "0";
            if (prnuWave2) prnuWave2.setAttribute("transform", "translate(44, 0)");
            if (prnuScore) prnuScore.textContent = "等待采样…";
            if (m1Val) m1Val.textContent = "求解相机外参…";
            if (m2Val) m2Val.textContent = "等待频谱扫描";
            if (m3Val) m3Val.textContent = "等待指纹对齐";
            if (m1Box) m1Box.classList.remove("pass");
            if (m2Box) m2Box.classList.remove("pass");
            if (m3Box) m3Box.classList.remove("pass");
            return;
          }

          if (card) {
            card.style.display = "flex";
            card.style.opacity = Math.min(1, pr * 18).toFixed(3);
          }

          // Phase 1 (0.00 -> 0.40): 3D Perspective wireframe + optical refraction ray + pedestrian displacement caliper
          if (pr < 0.40) {
            const u = pr / 0.40;
            const bP = Math.min(1, u * 2.2);
            const r1P = Math.max(0, Math.min(1, (u - 0.16) / 0.48));
            const r2P = Math.max(0, Math.min(1, (u - 0.34) / 0.54));
            if (svgPersp) svgPersp.style.opacity = Math.min(0.88, u * 2.6).toFixed(3);
            if (svgBase) svgBase.style.strokeDashoffset = String(Math.round(520 * (1 - bP)));
            if (svgRay1) svgRay1.style.strokeDashoffset = String(Math.round(420 * (1 - r1P)));
            if (svgRay2) svgRay2.style.strokeDashoffset = String(Math.round(420 * (1 - r2P)));
            if (svgLabels) svgLabels.style.opacity = Math.max(0, Math.min(1, (u - 0.25) / 0.35)).toFixed(3);
            if (elaWrap) {
              elaWrap.style.opacity = "0";
              elaWrap.style.clipPath = "inset(0 100% 0 0)";
            }
            if (elaBeam) elaBeam.style.opacity = "0";
            if (prnuWave2) prnuWave2.setAttribute("transform", "translate(44, 0)");
            if (prnuScore) prnuScore.textContent = "待对齐 · 相位偏移 +44px";

            const refErr = (0.162 - r1P * 0.148).toFixed(3);
            const walkM = (r2P * 14.2).toFixed(1);
            if (m1Val) m1Val.textContent = r2P > 0.92 ? `折射 ${refErr}px · 位移 +${walkM}m ✓` : `焦距 26mm · 折射 ${refErr}px`;
            if (m2Val) m2Val.textContent = "等待 ELA 扫描";
            if (m3Val) m3Val.textContent = "等待底噪对齐";
            if (m1Box) m1Box.classList.toggle("pass", r2P > 0.92);
            if (m2Box) m2Box.classList.remove("pass");
            if (m3Box) m3Box.classList.remove("pass");
            if (hudPhase) hudPhase.textContent = "STEP 1/3 · 三维视场重建 · 光路折射与运动学位移测算";
            if (hudMetric) hudMetric.textContent = `外参对齐 <1.2cm · 折射 ${refErr}px · +${walkM}m`;
            return;
          }

          // Phase 2 (0.40 -> 0.72): Real OpenCV warm terracotta ELA high-pass scan wiper across glass_7391.png!
          if (pr < 0.72) {
            const u = (pr - 0.40) / 0.32;
            if (svgPersp) svgPersp.style.opacity = "0.28";
            if (svgBase) svgBase.style.strokeDashoffset = "0";
            if (svgRay1) svgRay1.style.strokeDashoffset = "0";
            if (svgRay2) svgRay2.style.strokeDashoffset = "0";
            if (svgLabels) svgLabels.style.opacity = "0.52";
            if (m1Val) m1Val.textContent = "折射 0.014px · 位移 +14.2m ✓";
            if (m1Box) m1Box.classList.add("pass");

            const sweep = Math.min(1, u / 0.78);
            const fadeOut = u > 0.82 ? Math.max(0, 1 - (u - 0.82) / 0.18) : 1;
            const pct = sweep * 100;
            if (elaWrap) {
              elaWrap.style.opacity = fadeOut.toFixed(3);
              elaWrap.style.clipPath = `inset(0 ${(100 - pct).toFixed(1)}% 0 0)`;
            }
            if (elaBeam) {
              elaBeam.style.opacity = u < 0.80 ? "1" : fadeOut.toFixed(3);
              elaBeam.style.left = `${pct.toFixed(1)}%`;
            }
            const artPct = Math.max(0.2, 14.8 * (1 - sweep) + 0.2).toFixed(1);
            if (m2Val) m2Val.textContent = sweep > 0.9 ? "拼接异常 0 处 · 伪影 0.2% ✓" : `频谱扫描 · 伪影 ${artPct}%`;
            if (m2Box) m2Box.classList.toggle("pass", sweep > 0.9);
            if (m3Val) m3Val.textContent = "等待指纹对齐";
            if (m3Box) m3Box.classList.remove("pass");
            if (prnuWave2) prnuWave2.setAttribute("transform", "translate(44, 0)");
            if (prnuScore) prnuScore.textContent = "提取双帧 CMOS 传感器 PRNU 残差…";
            if (hudPhase) hudPhase.textContent = "STEP 2/3 · 高通噪点残差 (ELA) 扫描 7391 指痕边缘";
            if (hudMetric) hudMetric.textContent = `频谱接缝 0 处 · 生成伪影 ${artPct}%`;
            return;
          }

          // Phase 3 (0.72 -> 1.00): Anthropic Research dual-channel PRNU waveform slides into phase lock!
          const u = (pr - 0.72) / 0.28;
          const lockU = Math.min(1, u / 0.75);
          const ease = 1 - Math.pow(1 - lockU, 3);
          const shiftX = (1 - ease) * 44;
          const corr = 18.4 + ease * 80.0;
          if (svgPersp) svgPersp.style.opacity = "0.52";
          if (svgBase) svgBase.style.strokeDashoffset = "0";
          if (svgRay1) svgRay1.style.strokeDashoffset = "0";
          if (svgRay2) svgRay2.style.strokeDashoffset = "0";
          if (svgLabels) svgLabels.style.opacity = "0.95";
          if (elaWrap) elaWrap.style.opacity = "0";
          if (elaBeam) elaBeam.style.opacity = "0";
          if (prnuWave2) prnuWave2.setAttribute("transform", `translate(${shiftX.toFixed(1)}, 0)`);
          if (prnuScore) prnuScore.textContent = `Pearson r = ${(corr / 100).toFixed(3)}${lockU >= 0.96 ? " · 同块 CMOS 物理指纹锁定 ✓" : ""}`;
          if (m1Val) m1Val.textContent = "折射 0.014px · 位移 +14.2m ✓";
          if (m2Val) m2Val.textContent = "拼接异常 0 处 · 伪影 0.2% ✓";
          if (m3Val) m3Val.textContent = `同传感器直出 ${corr.toFixed(1)}%${lockU >= 0.96 ? " ✓" : ""}`;
          if (m1Box) m1Box.classList.add("pass");
          if (m2Box) m2Box.classList.add("pass");
          if (m3Box) m3Box.classList.toggle("pass", lockU >= 0.96);
          if (hudPhase) hudPhase.textContent = "STEP 3/3 · CMOS PRNU 传感器底噪双轨相位锁定";
          if (hudMetric) hudMetric.textContent = `Pearson r = ${(corr / 100).toFixed(3)} · 排除 PS 与 AI 生成`;
        },
      },
      start
    );
    return start + dur;
  }

  // Live animated Claude-Editorial Echo Kernel Packet Capture + NTP Hex Diff + Drift Stability Chart (Turn 5)
  function addEchoLoopbackProcess(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.4;
    const card = getEl(opts.cardEl);
    const deadPath = getEl(opts.deadPathEl);
    const loopPath = getEl(opts.loopPathEl);
    const dot = getEl(opts.dotEl);
    const clockEl = getEl(opts.clockEl);
    const pkt1 = getEl(opts.pkt1El);
    const pkt2 = getEl(opts.pkt2El);
    const pkt3 = getEl(opts.pkt3El);
    const driftLine = getEl(opts.driftLineEl);

    if (card) {
      card.style.display = "none";
      card.style.opacity = "0";
    }

    tl.to(
      { n: 0 },
      {
        n: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          if (pr <= 0.002) {
            if (card) {
              card.style.display = "none";
              card.style.opacity = "0";
            }
            if (deadPath) deadPath.style.strokeDashoffset = "260";
            if (loopPath) loopPath.style.strokeDashoffset = "380";
            if (driftLine) driftLine.style.strokeDashoffset = "620";
            if (pkt1) pkt1.style.opacity = "0";
            if (pkt2) pkt2.style.opacity = "0";
            if (pkt3) pkt3.style.opacity = "0";
            if (clockEl) clockEl.textContent = "Δt = 0 s";
            return;
          }
          if (card) {
            card.style.display = "flex";
            card.style.opacity = Math.min(1, pr * 16).toFixed(3);
          }
          const dP = Math.min(1, pr / 0.28);
          const lP = Math.max(0, Math.min(1, (pr - 0.24) / 0.44));
          const cP = Math.max(0, Math.min(1, (pr - 0.50) / 0.46));

          if (deadPath) deadPath.style.strokeDashoffset = String(Math.round(260 * (1 - dP)));
          if (loopPath) loopPath.style.strokeDashoffset = String(Math.round(380 * (1 - lP)));
          if (dot) {
            const x = 170 + lP * 308;
            const y = 58 + Math.sin(lP * Math.PI) * 24;
            dot.setAttribute("cx", x.toFixed(1));
            dot.setAttribute("cy", y.toFixed(1));
            dot.style.opacity = lP > 0.02 ? "1" : "0";
          }
          if (pkt1) pkt1.style.opacity = pr > 0.34 ? "1" : "0";
          if (pkt2) pkt2.style.opacity = pr > 0.50 ? "1" : "0";
          if (pkt3) pkt3.style.opacity = pr > 0.66 ? "1" : "0";
          if (driftLine) driftLine.style.strokeDashoffset = String(Math.round(620 * (1 - cP)));

          const secs = Math.round(Math.min(1, (pr - 0.18) / 0.68) * 94608000);
          const days = (Math.max(0, secs) / 86400).toFixed(1);
          if (clockEl) {
            if (pr >= 0.86) clockEl.textContent = "Δt = -94,608,000 s (-1095.0 天 · σ<14ms)";
            else clockEl.textContent = `Δt = -${Math.max(0, secs).toLocaleString("en-US")} s (-${days} 天)`;
          }
        },
      },
      start
    );
    return start + dur;
  }

  function addClaudeThinkSteps(tl, opts) {
    const start = opts.start;
    const lines = opts.lines || [];
    const lineDur = opts.lineDur || 1.35;
    const collapseHold = opts.collapseHold !== undefined ? opts.collapseHold : 0.4;
    const collapseAfter = opts.collapseAfter !== false;
    const boxNode = getEl(opts.boxEl);
    const starEl = opts.starEl;
    const topStarEl = opts.topStarEl;
    const labelEl = opts.labelEl;
    const stepsEl = opts.stepsEl;

    const linesTotal = Math.max(0.8, lines.length * lineDur);
    const totalDur = linesTotal + collapseHold;
    const finalSecs = opts.finalSecs || Math.max(2, Math.round(totalDur));
    const finalLabel = opts.finalLabel || `已思考 ${finalSecs} 秒 ›`;

    if (boxNode) {
      boxNode.style.display = "none";
      boxNode.style.opacity = "0";
    }
    if (topStarEl) tl.to(topStarEl, { rotation: "+=360", duration: linesTotal, ease: "power1.inOut" }, start);
    if (starEl) tl.to(starEl, { rotation: "+=360", duration: linesTotal, ease: "power1.inOut" }, start);

    tl.to(
      { k: 0 },
      {
        k: 1,
        duration: totalDur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const curT = pr * totalDur;
          if (pr <= 0.001) {
            if (boxNode) {
              boxNode.style.display = "none";
              boxNode.style.opacity = "0";
            }
            if (labelEl) labelEl.textContent = "正在思考…";
            if (stepsEl) {
              stepsEl.style.display = "flex";
              stepsEl.innerHTML = "";
            }
            return;
          }
          if (boxNode) {
            boxNode.style.display = "flex";
            boxNode.style.opacity = Math.min(1, pr * 12).toFixed(3);
          }
          if (curT >= linesTotal) {
            if (labelEl) labelEl.textContent = finalLabel;
            if (stepsEl) {
              if (collapseAfter) {
                stepsEl.style.display = "none";
              } else {
                stepsEl.style.display = "flex";
                stepsEl.innerHTML = lines.map((ln) => `<div class="cl-think-line">${ln}</div>`).join("");
              }
            }
            return;
          }
          if (labelEl) labelEl.textContent = `正在思考 · ${curT.toFixed(1)}s`;
          if (stepsEl) {
            stepsEl.style.display = "flex";
            const htmlParts = [];
            for (let idx = 0; idx < lines.length; idx++) {
              const segStart = idx * lineDur;
              if (curT < segStart) break;
              const segP = Math.min(1, (curT - segStart) / (lineDur * 0.78));
              const chars = Math.max(1, Math.floor(segP * lines[idx].length));
              htmlParts.push(`<div class="cl-think-line">${lines[idx].slice(0, chars)}</div>`);
            }
            stepsEl.innerHTML = htmlParts.join("");
          }
        },
      },
      start
    );
    return start + totalDur;
  }

  function addRefToolCard(tl, opts) {
    const start = opts.start;
    const cardNode = getEl(opts.cardEl);
    const headerEl = opts.headerEl;
    const steps = opts.steps || [];
    const doneHeaderText = opts.doneHeaderText || `使用了 ${steps.length} 个工具`;

    const durations = steps.map((s) => s.dur || 1.15);
    const totalDur = Math.max(0.4, durations.reduce((a, b) => a + b, 0));

    const ranges = [];
    let acc = 0;
    for (let i = 0; i < steps.length; i++) {
      ranges.push({ start: acc, end: acc + durations[i], step: steps[i] });
      acc += durations[i];
    }

    if (cardNode) {
      cardNode.style.display = "none";
      cardNode.style.opacity = "0";
    }

    tl.to(
      { q: 0 },
      {
        q: 1,
        duration: totalDur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const curT = pr * totalDur;

          if (pr <= 0.001) {
            if (cardNode) {
              cardNode.style.display = "none";
              cardNode.style.opacity = "0";
            }
            if (headerEl) headerEl.textContent = "正在使用工具";
            for (const r of ranges) {
              if (r.step.itemEl) r.step.itemEl.style.opacity = "0";
              if (r.step.subEl) r.step.subEl.style.opacity = "0";
              if (r.step.stateEl) {
                r.step.stateEl.className = "cl-step-state running";
                r.step.stateEl.textContent = "";
                r.step.stateEl.style.transform = "rotate(0deg)";
              }
            }
            return;
          }

          if (cardNode) {
            cardNode.style.display = "block";
            cardNode.style.opacity = Math.min(1, pr * 10).toFixed(3);
          }

          if (pr >= 0.992) {
            if (headerEl) headerEl.textContent = doneHeaderText;
            for (const r of ranges) {
              if (r.step.itemEl) r.step.itemEl.style.opacity = "1";
              if (r.step.subEl) r.step.subEl.style.opacity = "1";
              if (r.step.stateEl) {
                r.step.stateEl.className = "cl-step-state done";
                r.step.stateEl.textContent = "✓";
                r.step.stateEl.style.transform = "rotate(0deg)";
              }
            }
            return;
          }

          if (headerEl) headerEl.textContent = "正在使用工具";
          for (const r of ranges) {
            const { itemEl, subEl, stateEl } = r.step;
            if (curT < r.start) {
              if (itemEl) itemEl.style.opacity = "0";
              if (subEl) subEl.style.opacity = "0";
              if (stateEl) {
                stateEl.className = "cl-step-state running";
                stateEl.textContent = "";
              }
            } else if (curT < r.end) {
              const localP = (curT - r.start) / (r.end - r.start);
              if (itemEl) itemEl.style.opacity = "1";
              if (subEl) subEl.style.opacity = localP >= 0.35 ? "1" : "0.18";
              if (stateEl) {
                stateEl.className = "cl-step-state running";
                stateEl.textContent = "";
                stateEl.style.transform = `rotate(${Math.round(localP * 540)}deg)`;
              }
            } else {
              if (itemEl) itemEl.style.opacity = "1";
              if (subEl) subEl.style.opacity = "1";
              if (stateEl) {
                stateEl.className = "cl-step-state done";
                stateEl.textContent = "✓";
                stateEl.style.transform = "rotate(0deg)";
              }
            }
          }
        },
      },
      start
    );
    return start + totalDur + 0.14;
  }

  function tokenizeHtmlChunks(html) {
    const tokens = [];
    let i = 0;
    while (i < html.length) {
      if (html[i] === "<") {
        const close = html.indexOf(">", i);
        if (close !== -1) {
          tokens.push({ isTag: true, text: html.slice(i, close + 1) });
          i = close + 1;
          continue;
        }
      }
      const chunkLen = Math.min(2, html.length - i);
      let slice = "";
      let j = 0;
      while (j < chunkLen && html[i + j] !== "<") {
        slice += html[i + j];
        j++;
      }
      tokens.push({ isTag: false, text: slice });
      i += j;
    }

    let cum = 0;
    const framed = [];
    for (const tk of tokens) {
      if (tk.isTag) {
        cum += tk.text === "<br/>" || tk.text === "<br>" ? 3.2 : 0.01;
      } else {
        const ch = tk.text[tk.text.length - 1];
        const hasPunct = "，。：！？、；…—".includes(ch);
        cum += tk.text.length * 0.45 + (hasPunct ? 2.4 : 0.05);
      }
      framed.push({ tk, cum });
    }
    const maxCum = Math.max(1, cum);
    framed.forEach((f) => {
      f.norm = f.cum / maxCum;
    });
    return framed;
  }

  function addClaudeStream(tl, opts) {
    const start = opts.start;
    const html = opts.html;
    const containerEl = getEl(opts.containerEl);
    const cps = opts.charsPerSec || 22;
    const tokens = tokenizeHtmlChunks(html);
    const plainLen = html.replace(/<[^>]*>/g, "").length;
    const dur = opts.duration || Math.max(1.5, plainLen / cps);

    if (containerEl) {
      containerEl.style.display = "none";
      containerEl.innerHTML = "";
    }

    let lastStreamHtml = null;
    tl.to(
      { s: 0 },
      {
        s: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          if (!containerEl) return;
          const pr = this.progress();
          if (pr <= 0.001) {
            if (lastStreamHtml === "__NONE__") return;
            lastStreamHtml = "__NONE__";
            containerEl.style.display = "none";
            containerEl.innerHTML = "";
            return;
          }
          if (containerEl.style.display !== "block") containerEl.style.display = "block";
          if (pr >= 0.995) {
            if (lastStreamHtml === "__DONE__") return;
            lastStreamHtml = "__DONE__";
            containerEl.innerHTML = html;
            return;
          }
          let out = "";
          for (let i = 0; i < tokens.length; i++) {
            if (tokens[i].norm <= pr) {
              out += tokens[i].tk.text;
            } else if (tokens[i].tk.isTag && tokens[i].tk.text.startsWith("</")) {
              out += tokens[i].tk.text;
            } else {
              break;
            }
          }
          const nextHtml = out + '<span class="stream-caret"></span>';
          if (nextHtml !== lastStreamHtml) {
            lastStreamHtml = nextHtml;
            containerEl.innerHTML = nextHtml;
          }
        },
      },
      start
    );
    return start + dur;
  }

  // Unified GSAP-conflict-free Photo Viewer Zoom & Pan (ZERO inline style vs GSAP transform snap!)
  function addPhotoZoom(tl, opts) {
    const start = opts.start;
    const imgEl = opts.imgEl;
    const curEl = opts.curEl;
    const thumbEl = opts.thumbEl;
    const fillEl = opts.fillEl;
    const pctEl = opts.pctEl;
    const toastEl = opts.toastEl;

    const fromScale = opts.fromScale || 1.0;
    const toScale = opts.toScale || 2.28;
    const trackLeftX = opts.trackLeftX;
    const trackW = opts.trackW || 220;
    const trackY = opts.trackY;
    const zoomDur = opts.zoomDur || 1.35;

    const fracFrom = Math.max(0, Math.min(1, (fromScale - 0.4) / 3.0));
    const fracTo = Math.max(0, Math.min(1, (toScale - 0.4) / 3.0));
    const xStart = trackLeftX + fracFrom * trackW;
    const xEnd = trackLeftX + fracTo * trackW;

    const moveToThumb = start;
    const dragStart = opts.cursor
      ? opts.cursor.moveTo(tl, xStart, trackY, moveToThumb, { duration: 0.36 })
      : start + 0.36;
    const dragEnd = dragStart + zoomDur;

    if (opts.cursor) {
      opts.cursor.moveTo(tl, xEnd, trackY, dragStart, { duration: zoomDur, bow: 0, noOvershoot: true, easeMode: "power2.inOut" });
    } else if (curEl) {
      tl.to(curEl, { x: xStart, y: trackY, duration: 0.34, ease: "power2.out" }, moveToThumb);
      tl.to(curEl, { x: xEnd, y: trackY, duration: zoomDur, ease: "power2.inOut" }, dragStart);
    }
    if (opts.baseOrigin && imgEl) imgEl.style.transformOrigin = opts.baseOrigin;
    if (toastEl) tl.to(toastEl, { opacity: 1, duration: 0.14 }, dragStart);

    tl.to(
      { z: 0 },
      {
        z: 1,
        duration: zoomDur,
        ease: "power2.inOut",
        onUpdate: function () {
          const pr = this.progress();
          const sc = fromScale + (toScale - fromScale) * pr;
          const pct = Math.round(sc * 100);
          const frac = (fracFrom + (fracTo - fracFrom) * pr) * 100;
          if (imgEl) imgEl.style.transform = `translate3d(0px, 0px, 0) scale(${sc.toFixed(3)})`;
          if (fillEl) fillEl.style.width = `${frac.toFixed(1)}%`;
          if (thumbEl) thumbEl.style.left = `${frac.toFixed(1)}%`;
          if (pctEl) pctEl.textContent = `${pct}%`;
          if (toastEl) toastEl.textContent = `${pct}%`;
        },
      },
      dragStart
    );

    if (toastEl) tl.to(toastEl, { opacity: 0, duration: 0.3 }, dragEnd + 0.55);

    if (opts.panX !== undefined || opts.panY !== undefined) {
      const px = opts.panX || 0;
      const py = opts.panY || 0;
      const cx0 = opts.canvasDragFromX || 960;
      const cy0 = opts.canvasDragFromY || 460;
      if (opts.cursor) {
        opts.cursor.moveTo(tl, cx0, cy0, dragEnd + 0.08, { duration: 0.34 });
        opts.cursor.moveTo(tl, cx0 + px * 0.6, cy0 + py * 0.6, dragEnd + 0.44, { duration: 0.55, bow: 8, noOvershoot: true, easeMode: "power2.inOut" });
      } else if (curEl) {
        tl.to(curEl, { x: cx0, y: cy0, duration: 0.3, ease: "power2.out" }, dragEnd + 0.08);
        tl.to(curEl, { x: cx0 + px * 0.6, y: cy0 + py * 0.6, duration: 0.55, ease: "power2.inOut" }, dragEnd + 0.42);
      }
      tl.to(
        { pn: 0 },
        {
          pn: 1,
          duration: 0.55,
          ease: "power2.inOut",
          onUpdate: function () {
            const p = this.progress();
            if (imgEl) imgEl.style.transform = `translate3d(${(px * p).toFixed(1)}px, ${(py * p).toFixed(1)}px, 0) scale(${toScale.toFixed(3)})`;
          },
        },
        dragEnd + 0.44
      );
      return dragEnd + 1.05;
    }
    return dragEnd + 0.25;
  }

  // Smooth cinematic zoom-back-out to 100% before closing Photo Viewer (ZERO abrupt cut!)
  function addPhotoZoomOut(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 0.62;
    const imgEl = opts.imgEl;
    const thumbEl = opts.thumbEl;
    const fillEl = opts.fillEl;
    const pctEl = opts.pctEl;
    const fromScale = opts.fromScale || 2.28;
    const fromX = opts.fromX || 0;
    const fromY = opts.fromY || 0;
    const fracFrom = Math.max(0, Math.min(1, (fromScale - 0.4) / 3.0));
    const fracTo = Math.max(0, Math.min(1, (1.0 - 0.4) / 3.0));

    tl.to(
      { zo: 0 },
      {
        zo: 1,
        duration: dur,
        ease: "power2.inOut",
        onUpdate: function () {
          const p = this.progress();
          const sc = fromScale + (1.0 - fromScale) * p;
          const tx = fromX * (1 - p);
          const ty = fromY * (1 - p);
          const pct = Math.round(sc * 100);
          const frac = (fracFrom + (fracTo - fracFrom) * p) * 100;
          if (imgEl) imgEl.style.transform = `translate3d(${tx.toFixed(1)}px, ${ty.toFixed(1)}px, 0) scale(${sc.toFixed(3)})`;
          if (fillEl) fillEl.style.width = `${frac.toFixed(1)}%`;
          if (thumbEl) thumbEl.style.left = `${frac.toFixed(1)}%`;
          if (pctEl) pctEl.textContent = `${pct}%`;
        },
      },
      start
    );
    return start + dur;
  }

  function addDayCard(tl, opts) {
    const start = opts.start;
    const cardEl = opts.cardEl;
    const hideEls = opts.hideEls || [];
    const holdDur = opts.holdDur || 1.65;
    const fadeInDur = 0.45;
    const fadeOutDur = 0.45;
    const peakAt = start + fadeInDur;
    const outAt = peakAt + holdDur;

    if (hideEls.length) {
      tl.to(hideEls, { opacity: 0, duration: fadeInDur * 0.85, ease: "power2.out" }, start);
    }
    tl.to(cardEl, { opacity: 1, duration: fadeInDur, ease: "power2.out" }, start);

    if (opts.onMidpoint) {
      tl.to(
        { d: 0 },
        {
          d: 1,
          duration: 0.06,
          onUpdate: function () {
            opts.onMidpoint(this.progress() >= 0.5);
          },
        },
        peakAt + holdDur * 0.45
      );
    }

    tl.to(cardEl, { opacity: 0, duration: fadeOutDur, ease: "power2.in" }, outAt);
    if (hideEls.length) {
      tl.to(hideEls, { opacity: 1, duration: fadeOutDur, ease: "power2.out" }, outAt + 0.1);
    }
    return outAt + fadeOutDur + 0.15;
  }

  // Deterministic live auto-scroll pinning (dirty-checked, zero redundant layout reflow on static frames!)
  function addAutoScroll(tl, arg2, arg3) {
    const vps = [];
    if (typeof arg2 === "string" || (arg2 && typeof arg2 === "object" && arg2.scrollTop !== undefined)) {
      const el = getEl(arg2);
      if (el) vps.push(el);
    } else if (arg3 && typeof arg3 === "object") {
      if (arg3.phoneVp) vps.push(getEl(arg3.phoneVp));
      if (arg3.claudeVp) vps.push(getEl(arg3.claudeVp));
    }
    const pinScroll = () => {
      for (let i = 0; i < vps.length; i++) {
        const vp = vps[i];
        if (vp && vp.scrollHeight !== undefined) {
          const target = Math.max(0, vp.scrollHeight - vp.clientHeight);
          if (Math.abs(vp.scrollTop - target) > 0.5) vp.scrollTop = target;
        }
      }
      if (tl._imeAnchors && tl._imeAnchors.length) {
        for (let i = 0; i < tl._imeAnchors.length; i++) {
          const a = tl._imeAnchors[i];
          if (a.imeEl && a.imeEl.style.opacity === "1") {
            positionSogouIme(a.imeEl, a.typedEl, a.caretEl, a.baseLeft, a.maxLeft, a.charW, 0);
          }
        }
      }
    };
    const prevOnUpdate = tl.eventCallback("onUpdate");
    tl.eventCallback("onUpdate", function () {
      if (typeof prevOnUpdate === "function") prevOnUpdate.apply(this, arguments);
      pinScroll();
    });
  }

  // Generalized live optical wiper reveal (Ep2 +800% relay boost, Ep3 400% puddle zoom)
  function addWiperReveal(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.2;
    const afterWrap = getEl(opts.afterEl);
    const beam = getEl(opts.beamEl);
    const svgEl = getEl(opts.svgEl);
    const phaseEl = getEl(opts.phaseEl);
    const metricEl = getEl(opts.metricEl);
    const phase1 = opts.phase1 || "SCAN 1/2 · 扫描暗部残差";
    const phase2 = opts.phase2 || "SCAN 2/2 · 目标特征锁定";
    const metricFn = opts.metricFn || ((p) => `${Math.round(p * 100)}%`);

    tl.to(
      { w: 0 },
      {
        w: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          if (pr <= 0.002) {
            if (afterWrap) afterWrap.style.clipPath = "inset(0 100% 0 0)";
            if (beam) beam.style.opacity = "0";
            if (svgEl) svgEl.style.opacity = "0";
            return;
          }
          const sweep = Math.min(1, pr / 0.72);
          const sEase = sweep < 0.5 ? 2 * sweep * sweep : 1 - 2 * (1 - sweep) * (1 - sweep);
          const pct = sEase * 100;
          if (afterWrap) afterWrap.style.clipPath = `inset(0 ${(100 - pct).toFixed(1)}% 0 0)`;
          if (beam) {
            beam.style.opacity = pr < 0.74 ? "1" : Math.max(0, 1 - (pr - 0.74) / 0.1).toFixed(3);
            beam.style.left = `${pct.toFixed(1)}%`;
          }
          if (svgEl) {
            svgEl.style.opacity = pr > 0.70 ? Math.min(1, (pr - 0.70) / 0.22).toFixed(3) : "0";
          }
          if (phaseEl) phaseEl.textContent = pr < 0.72 ? phase1 : phase2;
          if (metricEl) metricEl.textContent = metricFn(pr);
        },
      },
      start
    );
    return start + dur;
  }

  // Live byte-by-byte corrupted UTF-8 Viterbi beam-search decoder (Ep3 showstopper!)
  function addViterbiDecode(tl, opts) {
    const start = opts.start;
    const rows = opts.rows || [];
    const rowDur = opts.rowDur || 1.35;
    const card = getEl(opts.cardEl);
    const hudPhase = getEl(opts.hudPhaseEl);
    const hudMetric = getEl(opts.hudMetricEl);
    const totalDur = Math.max(1.0, rows.length * rowDur + 0.5);

    if (card) {
      card.style.display = "none";
      card.style.opacity = "0";
    }

    tl.to(
      { vd: 0 },
      {
        vd: 1,
        duration: totalDur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const curT = pr * totalDur;
          if (pr <= 0.002) {
            if (card) {
              card.style.display = "none";
              card.style.opacity = "0";
            }
            for (const r of rows) {
              const rowEl = getEl(r.rowEl);
              const txtEl = getEl(r.txtEl);
              const confEl = getEl(r.confEl);
              if (rowEl) {
                rowEl.classList.remove("decoded");
                rowEl.style.opacity = "0";
              }
              if (txtEl) txtEl.textContent = r.raw;
              if (confEl) confEl.textContent = "损坏 64%";
            }
            return;
          }
          if (card) {
            card.style.display = "flex";
            card.style.opacity = Math.min(1, pr * 16).toFixed(3);
          }
          let doneCount = 0;
          for (let i = 0; i < rows.length; i++) {
            const r = rows[i];
            const rowEl = getEl(r.rowEl);
            const txtEl = getEl(r.txtEl);
            const confEl = getEl(r.confEl);
            const rStart = i * rowDur;
            if (curT < rStart) {
              if (rowEl) {
                rowEl.style.opacity = "0.28";
                rowEl.classList.remove("decoded");
              }
              if (txtEl) txtEl.textContent = r.raw;
              if (confEl) confEl.textContent = "等待解码";
            } else if (curT < rStart + rowDur * 0.72) {
              const lp = (curT - rStart) / (rowDur * 0.72);
              if (rowEl) {
                rowEl.style.opacity = "1";
                rowEl.classList.remove("decoded");
              }
              const plain = r.plain;
              const cut = Math.floor(lp * plain.length);
              const tail = r.raw.slice(Math.min(r.raw.length - 1, Math.floor(lp * r.raw.length)));
              if (txtEl) txtEl.textContent = plain.slice(0, cut) + " " + tail;
              if (confEl) confEl.textContent = `P=${(0.42 + lp * 0.54).toFixed(2)}`;
            } else {
              doneCount++;
              if (rowEl) {
                rowEl.style.opacity = "1";
                rowEl.classList.add("decoded");
              }
              if (txtEl) txtEl.innerHTML = r.html;
              if (confEl) confEl.textContent = r.conf || "P=0.98 ✓";
            }
          }
          if (hudPhase) {
            hudPhase.textContent = doneCount >= rows.length ? `VITERBI DECODER · ${rows.length} 条受损消息重构完成` : `VITERBI BEAM SEARCH · 正在解码第 ${Math.min(rows.length, doneCount + 1)}/${rows.length} 条字节流`;
          }
          if (hudMetric) {
            hudMetric.textContent = doneCount >= rows.length ? "语言先验锁定 · 平均置信度 98.2% ✓" : `路径剪枝中 · 恢复率 ${Math.round((doneCount / rows.length) * 100)}%`;
          }
        },
      },
      start
    );
    return start + totalDur;
  }

  // Original 10x10 Live Stochastic Outcome Lattice + Real-Time SNR Threshold Histogram (Ep3, 100% deterministic & seek-safe!)
  function addMonteCarloAnim(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.4;
    const canvas = getEl(opts.canvasEl || opts.svgEl);
    const okEl = getEl(opts.okEl);
    const failEl = getEl(opts.failEl);
    const nEl = getEl(opts.nEl);
    const okSubEl = getEl(opts.okSubEl);
    const failSubEl = getEl(opts.failSubEl);
    const barOk = getEl(opts.barOkEl);
    const barFail = getEl(opts.barFailEl);
    const totalTrials = opts.totalTrials || 1000000;
    const targetOk = opts.targetOk !== undefined ? opts.targetOk : 4.7;
    const targetSurvCount = Math.round((totalTrials * targetOk) / 100) + 12; // 47,012 / 1,000,000 = 4.7012%
    const targetDeadCount = totalTrials - targetSurvCount;

    // Seeded deterministic PRNG (Mulberry32) -> 100% seek-safe across GPU Chrome workers!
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

    const rng = mulberry32(20230519);
    function randn() {
      const u1 = Math.max(1e-7, rng());
      const u2 = rng();
      return Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
    }

    // Generate 3,400 correlated 2D phase-space sample clusters (each ~= 294 parallel GPU paths -> 1,000,000 total!)
    // X = SNR in [-25.5, -10.5] dB (threshold wall at -14.0 dB), Y = burst loss jitter in [50%, 84%]
    // Exact 4.7% survival ratio (160 razor-sharp emerald stars right of -14.0 dB vs 3,240 crimson collapse nebula!)
    const PARTICLE_N = 3400;
    const particles = [];
    const BINS = 48;
    const binCounts = new Float32Array(BINS);
    const SNR_MIN = -25.5;
    const SNR_MAX = -10.5;
    const SNR_WALL = -14.0;
    const targetSurvDots = Math.round((PARTICLE_N * targetOk) / 100); // 160 crisp emerald survivors

    for (let i = 0; i < PARTICLE_N; i++) {
      const isSurv = i < targetSurvDots;
      let snr, jitter;
      if (isSurv) {
        // Exponential tail past -14.0 dB survival wall
        const tail = -Math.log(Math.max(1e-4, 1 - rng() * 0.96)) * 0.88;
        snr = Math.min(SNR_MAX - 0.25, SNR_WALL + 0.08 + tail);
        // Lower-right coherent survival pocket (lower burst loss jitter!)
        jitter = Math.max(51.2, Math.min(72.5, 62.0 - (snr - SNR_WALL) * 2.1 + randn() * 3.2));
      } else {
        // Dense crimson collapse nebula left of -14.0 dB (mean -18.6 dB, sd 2.25 dB)
        let s = -18.65 + randn() * 2.35;
        while (s >= SNR_WALL - 0.06 || s <= SNR_MIN + 0.25) {
          s = -18.65 + randn() * 2.35;
        }
        snr = s;
        // Negatively correlated with SNR: worse SNR -> higher burst loss jitter
        const baseJ = 65.5 + (-18.6 - snr) * 1.65;
        jitter = Math.max(51.5, Math.min(83.2, baseJ + randn() * 4.4));
      }

      const binIdx = Math.max(0, Math.min(BINS - 1, Math.floor(((snr - SNR_MIN) / (SNR_MAX - SNR_MIN)) * BINS)));
      binCounts[binIdx] += 1;

      const u = (snr - SNR_MIN) / (SNR_MAX - SNR_MIN);
      const v = 1 - (jitter - 50) / 34; // 0=top (84%), 1=bottom (50%)
      // Wavefront arrival combines log-time burst + subtle spatial sweep so emergence looks alive & organic
      const arriveAt = Math.min(0.92, Math.pow(rng(), 0.78) * 0.84 + u * 0.07);
      particles.push({
        u,
        v,
        snr,
        isSurv,
        arriveAt,
        size: isSurv ? 1.65 + rng() * 0.85 : 1.4 + rng() * 1.0,
        phase: rng() * Math.PI * 2,
      });
    }
    // Smooth histogram counts slightly for ultra-clean scientific PDF silhouette while keeping realistic statistical grain
    let maxBin = 1;
    const smoothBins = new Float32Array(BINS);
    for (let i = 0; i < BINS; i++) {
      const prev = binCounts[Math.max(0, i - 1)];
      const cur = binCounts[i];
      const next = binCounts[Math.min(BINS - 1, i + 1)];
      smoothBins[i] = prev * 0.22 + cur * 0.56 + next * 0.22;
      if (smoothBins[i] > maxBin) maxBin = smoothBins[i];
    }

    // Precompute realistic Law-of-Large-Numbers convergence trace (80 steps from log10(N)=2 -> 6)
    const CONV_STEPS = 80;
    const convVals = [];
    const convCi = [];
    let runningNoise = 0;
    for (let k = 0; k < CONV_STEPS; k++) {
      const f = k / (CONV_STEPS - 1);
      const nSim = Math.pow(10, 2 + f * 4); // 10^2 .. 10^6
      const se = Math.sqrt((targetOk * (100 - targetOk)) / nSim); // standard error in %
      const ci = Math.min(9.5, 1.96 * se * 1.35);
      runningNoise = runningNoise * 0.62 + randn() * se * 1.15;
      const damp = Math.pow(1 - f, 1.4);
      const val = Math.max(0.8, Math.min(14.5, targetOk + runningNoise * damp + Math.sin(k * 0.55) * se * 0.8 * damp));
      convVals.push(k >= CONV_STEPS - 3 ? targetOk : val);
      convCi.push(ci);
    }

    const wallU = (SNR_WALL - SNR_MIN) / (SNR_MAX - SNR_MIN);
    const wallBin = Math.floor(wallU * BINS);

    function drawCanvas(pr, curDead, curSurv) {
      if (!canvas || !canvas.getContext) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width;
      const H = canvas.height;
      ctx.clearRect(0, 0, W, H);

      // Deep Obsidian Scientific Telemetry Deck Background
      const bgGrad = ctx.createLinearGradient(0, 0, W, H);
      bgGrad.addColorStop(0, "#0b111b");
      bgGrad.addColorStop(0.55, "#0e1522");
      bgGrad.addColorStop(1, "#0a1019");
      ctx.fillStyle = bgGrad;
      ctx.fillRect(0, 0, W, H);

      // Subtle global telemetry micro-grid
      ctx.strokeStyle = "rgba(148, 163, 184, 0.065)";
      ctx.lineWidth = 1;
      for (let gx = 0; gx <= W; gx += 32) {
        ctx.beginPath();
        ctx.moveTo(gx, 0);
        ctx.lineTo(gx, H);
        ctx.stroke();
      }
      for (let gy = 0; gy <= H; gy += 32) {
        ctx.beginPath();
        ctx.moveTo(0, gy);
        ctx.lineTo(W, gy);
        ctx.stroke();
      }

      // ================= LEFT PANEL: 2D PHASE-SPACE MONTE CARLO CLOUD =================
      const lx = 16, ly = 14, lw = 628, lh = 348;
      ctx.fillStyle = "rgba(15, 23, 38, 0.88)";
      ctx.strokeStyle = "rgba(148, 163, 184, 0.22)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.roundRect(lx, ly, lw, lh, 10);
      ctx.fill();
      ctx.stroke();

      // Plot inner bounds (left panel)
      const px = lx + 62, py = ly + 46, pw = lw - 82, ph = lh - 98;
      const wallX = px + wallU * pw;

      // Subtle zone shading: crimson left, emerald right of -14dB laser wall
      const redZone = ctx.createLinearGradient(px, py, wallX, py);
      redZone.addColorStop(0, "rgba(220, 38, 38, 0.03)");
      redZone.addColorStop(1, "rgba(220, 38, 38, 0.12)");
      ctx.fillStyle = redZone;
      ctx.fillRect(px, py, wallX - px, ph);

      const grnZone = ctx.createLinearGradient(wallX, py, px + pw, py);
      grnZone.addColorStop(0, "rgba(34, 197, 94, 0.16)");
      grnZone.addColorStop(1, "rgba(34, 197, 94, 0.04)");
      ctx.fillStyle = grnZone;
      ctx.fillRect(wallX, py, px + pw - wallX, ph);

      // Inner coordinate gridlines
      ctx.strokeStyle = "rgba(148, 163, 184, 0.12)";
      ctx.lineWidth = 1;
      for (let i = 0; i <= 4; i++) {
        const yy = py + (ph * i) / 4;
        ctx.beginPath();
        ctx.moveTo(px, yy);
        ctx.lineTo(px + pw, yy);
        ctx.stroke();
      }
      for (let i = 0; i <= 5; i++) {
        const xx = px + (pw * i) / 5;
        ctx.beginPath();
        ctx.moveTo(xx, py);
        ctx.lineTo(xx, py + ph);
        ctx.stroke();
      }

      // Draw 3,400 Monte Carlo phase-space particles
      for (let i = 0; i < PARTICLE_N; i++) {
        const p = particles[i];
        if (pr < p.arriveAt) continue;
        const age = pr - p.arriveAt;
        const x = px + p.u * pw;
        const y = py + p.v * ph;

        if (p.isSurv) {
          if (age < 0.055) {
            ctx.fillStyle = "rgba(187, 247, 208, 0.95)";
            ctx.beginPath();
            ctx.arc(x, y, p.size * 1.9, 0, Math.PI * 2);
            ctx.fill();
          }
          ctx.fillStyle = "rgba(34, 197, 94, 0.26)";
          ctx.beginPath();
          ctx.arc(x, y, p.size * 1.95, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = "#4ade80";
          ctx.beginPath();
          ctx.arc(x, y, p.size, 0, Math.PI * 2);
          ctx.fill();
        } else {
          if (age < 0.04) {
            ctx.fillStyle = "rgba(251, 191, 36, 0.92)";
            ctx.beginPath();
            ctx.arc(x, y, p.size * 1.35, 0, Math.PI * 2);
            ctx.fill();
          } else {
            ctx.fillStyle = p.snr > -16.2 ? "rgba(249, 115, 22, 0.58)" : "rgba(239, 68, 68, 0.52)";
            ctx.fillRect(x - p.size * 0.65, y - p.size * 0.65, p.size * 1.3, p.size * 1.3);
          }
        }
      }

      // Sweeping vertical telemetry scan beam while sampling is active
      if (pr > 0.02 && pr < 0.96) {
        const scanX = px + ((pr * 2.4) % 1) * pw;
        const beamGrad = ctx.createLinearGradient(scanX - 36, 0, scanX + 4, 0);
        beamGrad.addColorStop(0, "rgba(56, 189, 248, 0)");
        beamGrad.addColorStop(0.85, "rgba(56, 189, 248, 0.18)");
        beamGrad.addColorStop(1, "rgba(125, 211, 252, 0.72)");
        ctx.fillStyle = beamGrad;
        ctx.fillRect(Math.max(px, scanX - 36), py, Math.min(40, scanX - px + 4), ph);
      }

      // Glowing -14.0 dB Laser Survival Wall
      ctx.save();
      ctx.strokeStyle = "#4ade80";
      ctx.lineWidth = 2.5;
      ctx.setLineDash([7, 5]);
      ctx.shadowColor = "rgba(74, 222, 128, 0.85)";
      ctx.shadowBlur = 10;
      ctx.beginPath();
      ctx.moveTo(wallX, py);
      ctx.lineTo(wallX, py + ph);
      ctx.stroke();
      ctx.restore();

      // Left Panel Header & Axis Labels
      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 21px NotoSansSC, sans-serif";
      ctx.fillText("2D 相空间抽样云（10⁶ 并发轨迹）", lx + 16, ly + 31);

      ctx.fillStyle = "#4ade80";
      ctx.font = "700 17.5px CascadiaMono, NotoSansSC, monospace";
      ctx.textAlign = "right";
      ctx.fillText("存活窗 > -14dB", lx + lw - 16, ly + 31);
      ctx.textAlign = "left";

      // Y-axis ticks (burst loss jitter)
      ctx.fillStyle = "#94a3b8";
      ctx.font = "600 15.5px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText("84%", px - 8, py + 12);
      ctx.fillText("67%", px - 8, py + ph * 0.5 + 5);
      ctx.fillText("50%", px - 8, py + ph + 4);
      ctx.textAlign = "left";

      // X-axis ticks (SNR)
      ctx.fillText("-25 dB", px, py + ph + 21);
      ctx.fillText("-19 dB", px + pw * 0.41, py + ph + 21);
      ctx.fillStyle = "#4ade80";
      ctx.font = "700 16px CascadiaMono, monospace";
      ctx.textAlign = "center";
      ctx.fillText("-14.0 dB 熔断壁", wallX, py + ph + 21);
      ctx.textAlign = "left";

      // Bottom telemetry strip inside left panel (100% locked to stat tiles!)
      ctx.font = "700 17px CascadiaMono, NotoSansSC, monospace";
      ctx.fillStyle = "#fca5a5";
      ctx.fillText("✕ 熔断 " + curDead.toLocaleString("en-US"), lx + 16, ly + lh - 10);
      ctx.fillStyle = "#4ade80";
      ctx.textAlign = "right";
      ctx.fillText("● 存活 " + curSurv.toLocaleString("en-US"), lx + lw - 16, ly + lh - 10);
      ctx.textAlign = "left";

      // ================= RIGHT TOP PANEL: 48-BIN CONTINUOUS SNR PDF =================
      const rx = 658, ry = 14, rw = 606, rh1 = 192;
      ctx.fillStyle = "rgba(15, 23, 38, 0.88)";
      ctx.strokeStyle = "rgba(148, 163, 184, 0.22)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.roundRect(rx, ry, rw, rh1, 10);
      ctx.fill();
      ctx.stroke();

      const hx = rx + 18, hy = ry + 42, hw = rw - 36, hh = rh1 - 70;
      const hWallX = hx + wallU * hw;

      // Survival right-tail highlight band
      ctx.fillStyle = "rgba(34, 197, 94, 0.14)";
      ctx.fillRect(hWallX, hy, hx + hw - hWallX, hh);

      // 48-Bin fine histogram + continuous spline envelope
      const hEase = 1 - Math.pow(1 - Math.min(1, pr * 1.12), 2.3);
      const binW = hw / BINS;
      const pts = [];
      for (let i = 0; i < BINS; i++) {
        const isSafe = i >= wallBin;
        const jit = pr < 0.94 ? 1 + Math.sin(pr * 28 + i * 1.3) * (1 - pr) * 0.24 : 1;
        const barH = Math.max(2, Math.min(hh - 4, (smoothBins[i] / maxBin) * (hh - 10) * hEase * jit));
        const bx = hx + i * binW;
        const by = hy + hh - barH;
        pts.push({ x: bx + binW * 0.5, y: by });

        if (isSafe) {
          const gBar = ctx.createLinearGradient(0, by, 0, hy + hh);
          gBar.addColorStop(0, "#4ade80");
          gBar.addColorStop(1, "#15803d");
          ctx.fillStyle = gBar;
        } else {
          const rBar = ctx.createLinearGradient(0, by, 0, hy + hh);
          rBar.addColorStop(0, i >= wallBin - 7 ? "#fb923c" : "#f87171");
          rBar.addColorStop(1, "rgba(153, 27, 27, 0.72)");
          ctx.fillStyle = rBar;
        }
        ctx.fillRect(bx + 1, by, Math.max(2, binW - 2.2), barH);
      }

      // Luminous smooth PDF density curve overlay
      if (pts.length > 2 && hEase > 0.05) {
        ctx.save();
        ctx.strokeStyle = "rgba(248, 250, 252, 0.88)";
        ctx.lineWidth = 2.2;
        ctx.shadowColor = "rgba(248, 250, 252, 0.45)";
        ctx.shadowBlur = 6;
        ctx.beginPath();
        ctx.moveTo(pts[0].x, pts[0].y);
        for (let i = 1; i < pts.length - 1; i++) {
          const mx = (pts[i].x + pts[i + 1].x) * 0.5;
          const my = (pts[i].y + pts[i + 1].y) * 0.5;
          ctx.quadraticCurveTo(pts[i].x, pts[i].y, mx, my);
        }
        ctx.lineTo(pts[pts.length - 1].x, pts[pts.length - 1].y);
        ctx.stroke();
        ctx.restore();
      }

      // -14dB Laser wall in PDF
      ctx.save();
      ctx.strokeStyle = "#4ade80";
      ctx.lineWidth = 2.3;
      ctx.setLineDash([6, 4]);
      ctx.shadowColor = "rgba(74, 222, 128, 0.8)";
      ctx.shadowBlur = 8;
      ctx.beginPath();
      ctx.moveTo(hWallX, hy);
      ctx.lineTo(hWallX, hy + hh);
      ctx.stroke();
      ctx.restore();

      // Baseline & crisp non-overlapping ticks for PDF
      ctx.strokeStyle = "rgba(148, 163, 184, 0.35)";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(hx, hy + hh);
      ctx.lineTo(hx + hw, hy + hh);
      ctx.stroke();

      ctx.fillStyle = "#fca5a5";
      ctx.font = "700 19.5px NotoSansSC, sans-serif";
      ctx.fillText("◀ 永久熔断密度区 (95.30%)", rx + 16, ry + 29);

      ctx.fillStyle = "#4ade80";
      ctx.font = "700 19.5px CascadiaMono, NotoSansSC, monospace";
      ctx.textAlign = "right";
      ctx.fillText("存活尾区 4.70%", rx + rw - 16, ry + 29);
      ctx.textAlign = "left";

      ctx.fillStyle = "#94a3b8";
      ctx.font = "600 15.5px CascadiaMono, monospace";
      ctx.fillText("-25 dB", hx, hy + hh + 20);
      ctx.fillStyle = "#4ade80";
      ctx.font = "700 16px CascadiaMono, monospace";
      ctx.textAlign = "center";
      ctx.fillText("-14 dB 熔断壁", hWallX - 6, hy + hh + 20);
      ctx.textAlign = "right";
      ctx.fillStyle = "#94a3b8";
      ctx.fillText("-10.5 dB", hx + hw, hy + hh + 20);
      ctx.textAlign = "left";

      // ================= RIGHT BOTTOM PANEL: LAW-OF-LARGE-NUMBERS CONVERGENCE CURVE =================
      const ry2 = 218, rh2 = 144;
      ctx.fillStyle = "rgba(15, 23, 38, 0.88)";
      ctx.strokeStyle = "rgba(148, 163, 184, 0.22)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.roundRect(rx, ry2, rw, rh2, 10);
      ctx.fill();
      ctx.stroke();

      const cx = rx + 60, cy = ry2 + 37, cw = rw - 78, ch = rh2 - 64;
      const mapY = (pct) => cy + ch - (Math.max(0, Math.min(15, pct)) / 15) * ch;
      const targetY = mapY(targetOk);

      // Horizontal asymptote grid
      ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
      ctx.lineWidth = 1;
      [0, 5, 10, 15].forEach((v) => {
        const yy = mapY(v);
        ctx.beginPath();
        ctx.moveTo(cx, yy);
        ctx.lineTo(cx + cw, yy);
        ctx.stroke();
      });

      // Dashed 4.70% convergence target line
      ctx.strokeStyle = "rgba(74, 222, 128, 0.52)";
      ctx.lineWidth = 1.6;
      ctx.setLineDash([5, 4]);
      ctx.beginPath();
      ctx.moveTo(cx, targetY);
      ctx.lineTo(cx + cw, targetY);
      ctx.stroke();
      ctx.setLineDash([]);

      // Progressive convergence curve & 95% confidence funnel up to current pr
      const maxK = Math.max(1, Math.min(CONV_STEPS - 1, Math.floor(pr * (CONV_STEPS - 1))));
      if (pr > 0.02) {
        ctx.fillStyle = "rgba(56, 189, 248, 0.16)";
        ctx.beginPath();
        for (let k = 0; k <= maxK; k++) {
          const xx = cx + (k / (CONV_STEPS - 1)) * cw;
          const yy = mapY(convVals[k] + convCi[k]);
          if (k === 0) ctx.moveTo(xx, yy);
          else ctx.lineTo(xx, yy);
        }
        for (let k = maxK; k >= 0; k--) {
          const xx = cx + (k / (CONV_STEPS - 1)) * cw;
          const yy = mapY(convVals[k] - convCi[k]);
          ctx.lineTo(xx, yy);
        }
        ctx.closePath();
        ctx.fill();

        ctx.save();
        const lineGrad = ctx.createLinearGradient(cx, 0, cx + cw, 0);
        lineGrad.addColorStop(0, "#fbbf24");
        lineGrad.addColorStop(0.55, "#38bdf8");
        lineGrad.addColorStop(1, "#4ade80");
        ctx.strokeStyle = lineGrad;
        ctx.lineWidth = 2.8;
        ctx.shadowColor = "rgba(74, 222, 128, 0.7)";
        ctx.shadowBlur = 8;
        ctx.beginPath();
        for (let k = 0; k <= maxK; k++) {
          const xx = cx + (k / (CONV_STEPS - 1)) * cw;
          const yy = mapY(convVals[k]);
          if (k === 0) ctx.moveTo(xx, yy);
          else ctx.lineTo(xx, yy);
        }
        ctx.stroke();

        const headX = cx + (maxK / (CONV_STEPS - 1)) * cw;
        const headY = mapY(convVals[maxK]);
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(headX, headY, 4.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }

      // Convergence panel headers & axis ticks
      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 18.5px NotoSansSC, sans-serif";
      ctx.fillText("大数定律收敛曲线 · 95% 置信带", rx + 16, ry2 + 26);

      ctx.fillStyle = "#38bdf8";
      ctx.font = "700 17px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText(pr >= 0.94 ? "CI: 4.70% ± 0.04%" : "σ 收敛中…", rx + rw - 16, ry2 + 26);
      ctx.textAlign = "left";

      ctx.fillStyle = "#94a3b8";
      ctx.font = "600 14.5px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText("15%", cx - 8, mapY(15) + 5);
      ctx.fillStyle = "#4ade80";
      ctx.fillText("4.7%", cx - 8, targetY + 5);
      ctx.fillStyle = "#94a3b8";
      ctx.fillText("0%", cx - 8, mapY(0) + 4);
      ctx.textAlign = "left";

      ctx.fillText("10²", cx, cy + ch + 19);
      ctx.textAlign = "center";
      ctx.fillText("10⁴", cx + cw * 0.5, cy + ch + 19);
      ctx.textAlign = "right";
      ctx.fillStyle = "#4ade80";
      ctx.font = "700 15px CascadiaMono, monospace";
      ctx.fillText("10⁶ (1,000,000)", cx + cw, cy + ch + 19);
      ctx.textAlign = "left";
    }

    // Initial clean t=0 render
    drawCanvas(0, 0, 0);

    let lastKey = -1;
    tl.to(
      { mc: 0 },
      {
        mc: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const key = Math.round(pr * 120);
          if (key === lastKey) return;
          lastKey = key;

          const nVal = Math.min(totalTrials, Math.round(Math.pow(pr, 1.35) * totalTrials));
          const kIdx = Math.max(0, Math.min(CONV_STEPS - 1, Math.floor(pr * (CONV_STEPS - 1))));
          const dispOk = pr <= 0.02 ? 0 : (pr >= 0.95 ? targetOk : convVals[kIdx]);
          const dispFail = pr <= 0.02 ? 0 : Math.max(0, 100 - dispOk);
          const curSurv = pr >= 0.95 ? targetSurvCount : Math.round((nVal * dispOk) / 100);
          const curDead = Math.max(0, nVal - curSurv);

          drawCanvas(pr, curDead, curSurv);

          if (nEl) nEl.textContent = "N = " + nVal.toLocaleString("en-US");
          if (okEl) okEl.textContent = dispOk.toFixed(2) + "%";
          if (failEl) failEl.textContent = dispFail.toFixed(2) + "%";
          if (okSubEl) okSubEl.textContent = "存活 " + curSurv.toLocaleString("en-US") + " 次";
          if (failSubEl) failSubEl.textContent = "熔断 " + curDead.toLocaleString("en-US") + " 次";
          if (barOk) barOk.style.width = Math.max(2, dispOk).toFixed(1) + "%";
          if (barFail) barFail.style.width = Math.max(2, dispFail).toFixed(1) + "%";
        },
      },
      start
    );
    return start + dur;
  }

  // Live Real-Time Millisecond Pulse-Window Timer & Waveform Scan Cursor (Ep4, 100% seek-safe!)
  function addPulseWindowTimer(tl, opts) {
    const start = opts.start;
    const end = opts.end;
    const windows = opts.windows || [];
    const scanLine = getEl(opts.scanLineEl);
    const scanDot = getEl(opts.scanDotEl);
    const timerEl = getEl(opts.timerEl);
    const dur = Math.max(0.5, end - start);

    // Map timeline second t -> SVG x-coordinate cleanly across the 4 pulse boxes:
    // WIN #1 box: x=61..119, WIN #2: x=211..269, WIN #3: x=361..419, WIN #4: x=511..569
    const boxes = [
      { x0: 61, x1: 119 },
      { x0: 211, x1: 269 },
      { x0: 361, x1: 419 },
      { x0: 511, x1: 569 },
    ];

    let lastTxt = "";
    let lastCls = "";
    let lastX = "";

    tl.to(
      { pt: 0 },
      {
        pt: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const curT = start + this.progress() * dur;
          let x = 22;
          let y = 58;
          let txt = "等待脉冲窗同步…";
          let cls = "ep4-live-timer wait";

          if (windows.length >= 4) {
            if (curT < windows[0].open) {
              const frac = Math.max(0, Math.min(1, (curT - start) / Math.max(0.1, windows[0].open - start)));
              x = 22 + frac * (boxes[0].x0 - 22);
              y = 58;
              const rem = Math.max(0, windows[0].open - curT);
              txt = `距 WIN #1 开启 · ${rem.toFixed(2)}s`;
              cls = rem < 0.6 ? "ep4-live-timer soon" : "ep4-live-timer wait";
            } else {
              let matched = false;
              for (let i = 0; i < 4; i++) {
                const w = windows[i];
                const b = boxes[i];
                if (curT >= w.open && curT <= w.close) {
                  const frac = (curT - w.open) / Math.max(0.1, w.close - w.open);
                  x = b.x0 + frac * (b.x1 - b.x0);
                  y = 17;
                  const rem = Math.max(0, w.close - curT);
                  txt = i === 3
                    ? `● 最终窗 WIN #4 开启 · 剩余 ${rem.toFixed(2)}s`
                    : `● WIN #${i + 1} 开启 · 剩余 ${rem.toFixed(2)}s`;
                  cls = i === 3 && rem < 0.8 ? "ep4-live-timer crit" : "ep4-live-timer open";
                  matched = true;
                  break;
                }
                if (i < 3 && curT > w.close && curT < windows[i + 1].open) {
                  const frac = (curT - w.close) / Math.max(0.1, windows[i + 1].open - w.close);
                  x = b.x1 + frac * (boxes[i + 1].x0 - b.x1);
                  y = 58;
                  const rem = Math.max(0, windows[i + 1].open - curT);
                  txt = `距 WIN #${i + 2} 开启 · ${rem.toFixed(2)}s`;
                  cls = rem < 0.6 ? "ep4-live-timer soon" : "ep4-live-timer wait";
                  matched = true;
                  break;
                }
              }
              if (!matched && curT > windows[3].close) {
                const frac = Math.min(1, (curT - windows[3].close) / 1.5);
                x = boxes[3].x1 + frac * (624 - boxes[3].x1);
                y = 59;
                txt = "✕ 4 次脉冲窗已耗尽 · 信道永久熔断";
                cls = "ep4-live-timer dead";
              }
            }
          }

          const xStr = x.toFixed(1);
          if (xStr !== lastX) {
            lastX = xStr;
            if (scanLine) {
              scanLine.setAttribute("x1", xStr);
              scanLine.setAttribute("x2", xStr);
              scanLine.setAttribute("opacity", "1");
            }
            if (scanDot) {
              scanDot.setAttribute("cx", xStr);
              scanDot.setAttribute("cy", String(y));
              scanDot.setAttribute("opacity", "1");
            }
          }
          if (timerEl) {
            if (txt !== lastTxt) {
              lastTxt = txt;
              timerEl.textContent = txt;
            }
            if (cls !== lastCls) {
              lastCls = cls;
              timerEl.className = cls;
            }
          }
        },
      },
      start
    );
  }

  window.V7 = {
    camFocus,
    camPhoneFocus,
    camClaudeComposer,
    camClaudeReply,
    createCursor,
    revealEl,
    addPinyinTyping,
    addCopyPasteToPhone,
    addSendClick,
    addSendReset,
    addClaudeThinkPill,
    addClaudeThinkSteps,
    addLedSuperResProcess,
    addForensicProcess,
    addEchoLoopbackProcess,
    addWiperReveal,
    addViterbiDecode,
    addMonteCarloAnim,
    addPulseWindowTimer,
    addRefToolCard,
    addClaudeStream,
    addStreamText: addClaudeStream,
    addPhotoZoom,
    addPhotoZoomOut,
    addDayCard,
    addAutoScroll,
  };
})();
