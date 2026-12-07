(function () {
  if (window.V6) return;

  function camFocus(focusX, focusY, scale, screenX = 960, screenY = 540) {
    const minX = 1920 - 1920 * scale;
    const minY = 1080 - 1080 * scale;
    const x = Math.min(0, Math.max(minX, Math.round(screenX - focusX * scale)));
    const y = Math.min(0, Math.max(minY, Math.round(screenY - focusY * scale)));
    return { x, y, scale };
  }

  // Compact phone view: simultaneously shows bottom messages AND input bar + Sogou IME
  function camPhoneFocus(centerY = 490, scale = 1.26) {
    return camFocus(271, centerY, scale, 480, 540);
  }

  function camPhoneChat(centerY = 480, scale = 1.32) {
    return camFocus(271, centerY, scale, 480, 540);
  }

  function camClaudeComposer() {
    return camFocus(1185, 865, 1.44, 960, 620);
  }

  function camClaudeReply(centerY = 420, scale = 1.38) {
    return camFocus(1195, centerY, scale, 960, 480);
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
          pushEntry(charDur * 0.9, {
            committed,
            preedit: "",
            pyText: "",
            cands: null,
            highlight: false,
          });
        }
        continue;
      }

      if (seg.backspace !== undefined) {
        const pause = seg.pause !== undefined ? seg.pause : backspacePause;
        pushEntry(pause, {
          committed,
          preedit: "",
          pyText: "",
          cands: null,
          highlight: false,
        });
        for (let i = 0; i < seg.backspace; i++) {
          committed = committed.slice(0, -1);
          pushEntry(charDur * 1.35, {
            committed,
            preedit: "",
            pyText: "",
            cands: null,
            highlight: false,
          });
        }
        continue;
      }

      const steps =
        seg.steps && seg.steps.length
          ? seg.steps
          : (() => {
              const rawPy = seg.py || "";
              const totalSyllables = rawPy.split("'").length;
              const baseCands = seg.cands || ["1." + seg.commit];
              const cleanSteps = [];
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
                cleanSteps.push({ p: sub, c: stepCands });
              }
              return cleanSteps;
            })();

      for (let i = 0; i < steps.length; i++) {
        const st = steps[i];
        const isLast = i === steps.length - 1;
        pushEntry(charDur, {
          committed,
          preedit: st.p,
          pyText: st.p,
          cands: st.c || seg.cands || ["1." + seg.commit],
          highlight: isLast && commitPause > 0,
        });
      }
      if (commitPause > 0 && steps.length > 0) {
        const lastStep = steps[steps.length - 1];
        pushEntry(commitPause, {
          committed,
          preedit: lastStep.p,
          pyText: lastStep.p,
          cands: lastStep.c || seg.cands || ["1." + seg.commit],
          highlight: true,
        });
      }
      committed += seg.commit;
      pushEntry(charDur * 0.55, {
        committed,
        preedit: "",
        pyText: "",
        cands: null,
        highlight: false,
      });
    }

    const totalDur = Math.max(0.1, t);
    return { entries, totalDur, fullText: committed };
  }

  function addPinyinTyping(tl, opts) {
    const charDur = opts.charDur || 0.048;
    const commitPause = opts.commitPause || 0.065;
    const backspacePause = opts.backspacePause || 0.24;
    const baseLeft = opts.baseLeft !== undefined ? opts.baseLeft : 14;
    const maxLeft = opts.maxLeft !== undefined ? opts.maxLeft : 320;
    const charW = opts.charWidth || 12;

    const { entries, totalDur, fullText } = buildPinyinSchedule(
      opts.segments,
      charDur,
      commitPause,
      backspacePause
    );

    const typedEl = opts.typedEl;
    const imeEl = opts.imeEl;
    const pyEl = opts.pyEl;
    const candsEl = opts.candsEl;
    const caretEl = opts.caretEl;

    const renderState = (st) => {
      if (st.preedit) {
        typedEl.innerHTML = st.committed + '<span class="ime-preedit">' + st.preedit + "</span>";
      } else {
        typedEl.textContent = st.committed;
      }
      if (imeEl && pyEl && candsEl) {
        if (st.cands && st.pyText) {
          imeEl.style.opacity = "1";
          pyEl.textContent = st.pyText;
          candsEl.innerHTML = st.cands
            .map((item, idx) =>
              idx === 0 ? '<span class="sel">' + item + "</span>" : "<span>" + item + "</span>"
            )
            .join("");
          const offsetLeft = Math.min(maxLeft, baseLeft + st.committed.length * charW);
          imeEl.style.left = offsetLeft + "px";
        } else {
          imeEl.style.opacity = "0";
        }
      }
    };

    if (caretEl) tl.to(caretEl, { opacity: 1, duration: 0.08 }, opts.start);

    tl.to(
      { p: 0 },
      {
        p: 1,
        duration: totalDur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          if (pr <= 0.001) {
            typedEl.textContent = "";
            if (imeEl) imeEl.style.opacity = "0";
            return;
          }
          if (pr >= 0.998) {
            typedEl.textContent = fullText;
            if (imeEl) imeEl.style.opacity = "0";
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
          renderState(entries[idx]);
        },
      },
      opts.start + 0.04
    );

    const endTime = opts.start + 0.04 + totalDur;
    if (imeEl) tl.to(imeEl, { opacity: 0, duration: 0.08 }, endTime);
    return { endTime, fullText };
  }

  function addSendClick(tl, opts) {
    const moveDur = opts.moveDur || 0.32;
    const clickTime = opts.start + moveDur;
    if (opts.curEl) {
      tl.to(opts.curEl, { x: opts.btnX, y: opts.btnY, duration: moveDur, ease: "power3.out" }, opts.start);
    }
    if (opts.sendBtnEl) {
      tl.to(opts.sendBtnEl, { scale: 0.88, duration: 0.07, yoyo: true, repeat: 1 }, clickTime);
    }
    tl.to(
      { s: 0 },
      {
        s: 1,
        duration: 0.06,
        onUpdate: function () {
          const clicked = this.progress() >= 0.5;
          if (opts.typedEl) {
            opts.typedEl.textContent = clicked ? "" : opts.fullText;
          }
          if (opts.caretEl) {
            opts.caretEl.style.opacity = clicked ? "0" : "1";
          }
          if (opts.chipEl) {
            opts.chipEl.style.display = clicked ? "none" : "inline-flex";
          }
        },
      },
      clickTime + 0.03
    );
    return clickTime + 0.1;
  }

  // Reference-style humanized step-by-step thinking block (100% seek-safe)
  function addClaudeThinkSteps(tl, opts) {
    const start = opts.start;
    const lines = opts.lines || [];
    const lineDur = opts.lineDur || 1.1;
    const collapseHold = opts.collapseHold !== undefined ? opts.collapseHold : 0.45;
    const collapseAfter = opts.collapseAfter !== false;
    const boxEl = opts.boxEl;
    const starEl = opts.starEl;
    const topStarEl = opts.topStarEl;
    const labelEl = opts.labelEl;
    const stepsEl = opts.stepsEl;

    const linesTotal = Math.max(0.8, lines.length * lineDur);
    const totalDur = linesTotal + collapseHold;
    const finalSecs = opts.finalSecs || Math.max(2, Math.round(totalDur));
    const finalLabel = opts.finalLabel || `已思考 ${finalSecs} 秒 ›`;

    if (boxEl) {
      tl.to(boxEl, { opacity: 1, y: 0, duration: 0.2, ease: "power2.out" }, start);
    }
    if (topStarEl) {
      tl.to(topStarEl, { rotation: "+=360", duration: linesTotal, ease: "power1.inOut" }, start);
    }
    if (starEl) {
      tl.to(starEl, { rotation: "+=360", duration: linesTotal, ease: "power1.inOut" }, start);
    }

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
            if (labelEl) labelEl.textContent = "正在思考…";
            if (stepsEl) {
              stepsEl.style.display = "flex";
              stepsEl.innerHTML = "";
            }
            return;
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

          if (labelEl) {
            labelEl.textContent = `正在思考 · ${curT.toFixed(1)}s`;
          }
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

  // Reference-style Tool Stepper Card (正在使用工具 -> spinning terracotta ring -> sage ✓ + 使用了 N 个工具)
  function addRefToolCard(tl, opts) {
    const start = opts.start;
    const cardEl = opts.cardEl;
    const headerEl = opts.headerEl;
    const steps = opts.steps || [];
    const doneHeaderText = opts.doneHeaderText || `使用了 ${steps.length} 个工具`;

    const durations = steps.map((s) => s.dur || 1.15);
    const totalDur = Math.max(0.4, durations.reduce((a, b) => a + b, 0));

    // Compute cumulative ranges
    const ranges = [];
    let acc = 0;
    for (let i = 0; i < steps.length; i++) {
      ranges.push({ start: acc, end: acc + durations[i], step: steps[i] });
      acc += durations[i];
    }

    tl.to(cardEl, { opacity: 1, y: 0, duration: 0.22, ease: "power2.out" }, start);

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
      start + 0.08
    );

    return start + 0.08 + totalDur + 0.14;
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

  // Readable humanized stream (~22 chars/sec default)
  function addClaudeStream(tl, opts) {
    const start = opts.start;
    const html = opts.html;
    const containerEl = opts.containerEl;
    const cps = opts.charsPerSec || 22;
    const tokens = tokenizeHtmlChunks(html);
    const plainLen = html.replace(/<[^>]*>/g, "").length;
    const dur = opts.duration || Math.max(1.5, plainLen / cps);

    tl.to(
      { s: 0 },
      {
        s: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          if (pr <= 0.001) {
            containerEl.innerHTML = "";
            return;
          }
          if (pr >= 0.995) {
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
          containerEl.innerHTML = out + '<span class="stream-caret"></span>';
        },
      },
      start
    );
    return start + dur;
  }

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
    const dragStart = start + 0.36;
    const dragEnd = dragStart + zoomDur;

    if (curEl) {
      tl.to(curEl, { x: xStart, y: trackY, duration: 0.34, ease: "power2.out" }, moveToThumb);
      tl.to(curEl, { x: xEnd, y: trackY, duration: zoomDur, ease: "power2.inOut" }, dragStart);
    }
    if (opts.baseOrigin && imgEl) {
      imgEl.style.transformOrigin = opts.baseOrigin;
    }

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
          if (imgEl) imgEl.style.transform = `scale(${sc.toFixed(3)})`;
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
      if (curEl) {
        tl.to(curEl, { x: opts.canvasDragFromX || 960, y: opts.canvasDragFromY || 460, duration: 0.3, ease: "power2.out" }, dragEnd + 0.08);
        tl.to(curEl, { x: (opts.canvasDragFromX || 960) + px * 0.6, y: (opts.canvasDragFromY || 460) + py * 0.6, duration: 0.55, ease: "power2.inOut" }, dragEnd + 0.42);
      }
      tl.to(imgEl, { x: px, y: py, duration: 0.55, ease: "power2.inOut" }, dragEnd + 0.42);
      return dragEnd + 1.05;
    }

    return dragEnd + 0.25;
  }

  // Dignified overnight / multi-day serif transition card (zero overlap!)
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

  window.V6 = {
    camFocus,
    camPhoneFocus,
    camPhoneChat,
    camClaudeComposer,
    camClaudeReply,
    addPinyinTyping,
    addSendClick,
    addClaudeThinkSteps,
    addRefToolCard,
    addClaudeStream,
    addPhotoZoom,
    addDayCard,
  };
})();
