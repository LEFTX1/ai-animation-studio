const fs = require("fs");

const ep = process.argv[2] || "ep02";
const compFile = `${ep}_full.html`;
const compId = `${ep.replace(/_/g, "-")}-full`;
const htmlPath = `e:/temp/echo-1095/compositions/${compFile}`;

global.window = {};
const dummyGrad = { addColorStop() {} };
const dummyCtx = new Proxy({}, {
  get(_, prop) {
    if (prop === "createLinearGradient" || prop === "createRadialGradient") return () => dummyGrad;
    if (prop === "measureText") return (s) => ({ width: String(s || "").length * 10 });
    return () => {};
  },
  set() { return true; },
});
function makeEl(id = "") {
  return {
    id,
    style: {},
    dataset: {},
    width: 1280,
    height: 376,
    textContent: "",
    innerHTML: "",
    className: "",
    scrollHeight: 0,
    clientHeight: 600,
    scrollTop: 0,
    offsetHeight: 60,
    parentElement: { classList: { contains() { return false; } }, scrollHeight: 0, scrollTop: 0 },
    classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
    setAttribute() {},
    querySelectorAll() { return []; },
    getContext() { return dummyCtx; },
  };
}
const elCache = new Map();
global.document = {
  getElementById: (id) => {
    if (!elCache.has(id)) elCache.set(id, makeEl(id));
    return elCache.get(id);
  },
  querySelector: (sel) => {
    const id = sel.startsWith("#") ? sel.slice(1) : sel;
    if (!elCache.has(id)) elCache.set(id, makeEl(id));
    return elCache.get(id);
  },
  querySelectorAll: () => [],
};

global.gsap = {
  set() {},
  timeline() {
    const ops = [];
    const cbs = {};
    return {
      _ops: ops,
      to(t, vars, at) {
        ops.push({ t, vars: vars || {}, at: Number(at || 0) });
      },
      fromTo(t, _from, vars, at) {
        ops.push({ t, vars: vars || {}, at: Number(at || 0) });
      },
      set(t, vars, at) {
        ops.push({ t: "SET:" + t, vars: vars || {}, at: Number(at || 0) });
      },
      eventCallback(name, fn) {
        if (fn !== undefined) cbs[name] = fn;
        return cbs[name] || null;
      },
    };
  },
};

eval(fs.readFileSync("e:/temp/echo-1095/assets/shared/v7_engine.js", "utf8"));
global.V7 = window.V7;
if (ep.startsWith("s2_") && fs.existsSync("e:/temp/echo-1095/assets/shared/s2_engine.js")) {
  eval(fs.readFileSync("e:/temp/echo-1095/assets/shared/s2_engine.js", "utf8"));
  global.S2 = window.S2;
}

const html = fs.readFileSync(htmlPath, "utf8");
const scripts = html.match(/<script>([\s\S]*?)<\/script>/g);
const code = scripts[scripts.length - 1].replace(/<\/?script>/g, "");
window.__timelines = {};
eval(code);

const totalDur = window.__v7TotalDur;
const tl = window.__timelines[compId];
if (!tl) throw new Error(`Timeline ${compId} not registered!`);
const ops = tl._ops;
const events = [];

for (const o of ops) {
  const dur = o.vars.duration || 0;
  if (o.t && o.t._voiceCue) {
    events.push({
      kind: "VOICE",
      id: o.t._voiceCue.id,
      start: Number(o.at.toFixed(3)),
      end: Number((o.at + dur).toFixed(3)),
      dur: Number(dur.toFixed(3)),
    });
  } else if (o.t && o.t._sfxTag) {
    events.push({
      kind: "SFX",
      tag: o.t._sfxTag,
      start: Number(o.at.toFixed(3)),
      dur: Number(dur.toFixed(3)),
    });
  } else if (o.vars.p === 1 && dur > 0.35 && o.vars.onUpdate && o.t && o.t._canvas) {
    events.push({ kind: "CANVAS", start: Number(o.at.toFixed(3)), end: Number((o.at + dur).toFixed(3)), dur: Number(dur.toFixed(3)) });
  } else if (o.vars.p === 1 && dur > 0.35 && o.vars.onUpdate) {
    events.push({ kind: "TYPING", start: Number(o.at.toFixed(3)), end: Number((o.at + dur).toFixed(3)), dur: Number(dur.toFixed(3)) });
  } else if (o.vars.s === 1 && dur === 0.06 && o.t && o.t._sendClick) {
    events.push({ kind: "SEND", start: Number(o.at.toFixed(3)), tag: o.t._sendClick });
  } else if (o.vars.r === 1 && o.t && o.t._revealTag) {
    events.push({ kind: "REVEAL", tag: o.t._revealTag, start: Number(o.at.toFixed(3)), dur: Number(dur.toFixed(3)) });
  } else if (o.vars.s === 1 && dur > 0.3 && o.vars.onUpdate) {
    events.push({ kind: "STREAM", start: Number(o.at.toFixed(3)), end: Number((o.at + dur).toFixed(3)), dur: Number(dur.toFixed(3)) });
  } else if (o.vars.z === 1 && dur > 0.3 && o.vars.onUpdate) {
    events.push({ kind: "ZOOM", start: Number(o.at.toFixed(3)), end: Number((o.at + dur).toFixed(3)), dur: Number(dur.toFixed(3)) });
  } else if (typeof o.t === "string" && !o.t.startsWith("SET:")) {
    events.push({ kind: "TWEEN", target: o.t, start: Number(o.at.toFixed(3)), dur: Number(dur.toFixed(3)) });
  }
}

const out = { total_duration: totalDur, id: compId, file: compFile, events };
const outPath = `e:/temp/echo-1095/assets/audio/${ep}_events.json`;
fs.writeFileSync(outPath, JSON.stringify(out, null, 2), "utf8");
const vCount = events.filter((e) => e.kind === "VOICE").length;
const sfxCount = events.filter((e) => e.kind === "SFX").length;
console.log(`${compId} | total_duration=${totalDur}s | events=${events.length} (voice=${vCount}, sfx=${sfxCount}) -> ${outPath}`);
for (const ev of events) {
  if (
    ev.kind === "VOICE" ||
    ev.kind === "SFX" ||
    ev.kind === "TYPING" ||
    (ev.kind === "REVEAL" && /^(pop-|send-|bul-|offline|fail-|alert-|scene-)/.test(ev.tag)) ||
    (ev.kind === "TWEEN" && /day|end-card|curtain/.test(ev.target))
  ) {
    console.log(`  ${ev.kind.padEnd(7)} ${(ev.id || ev.tag || ev.target || "").padEnd(22)} @${ev.start.toFixed(2)}s (dur=${(ev.dur || 0).toFixed(2)})`);
  }
}
