const fs = require("fs");
const path = require("path");

global.window = {};
function makeEl() {
  return {
    style: {},
    textContent: "",
    innerHTML: "",
    className: "",
    setAttribute() {},
  };
}
global.document = { getElementById: () => makeEl() };
global.gsap = {
  set() {},
  timeline() {
    const ops = [];
    return {
      _ops: ops,
      to(t, vars, at) {
        ops.push({
          t: typeof t === "string" ? t : t && t.tagName ? t.tagName : "OBJ",
          vars,
          at: Number(at || 0),
        });
      },
      set(t, vars, at) {
        ops.push({ t: "SET:" + t, vars, at: Number(at || 0) });
      },
    };
  },
};

eval(fs.readFileSync("e:/temp/echo-1095/assets/shared/v6_engine.js", "utf8"));
global.V6 = window.V6;

const FILES = [
  { key: "s01", file: "ep01v6_s01_discovery.html", tailPad: 1.4 },
  { key: "s02", file: "ep01v6_s02_forensics.html", tailPad: 2.6 },
  { key: "s03", file: "ep01v6_s03_trust_and_night.html", tailPad: 1.4 },
  { key: "s04", file: "ep01v6_s04_ai_search_and_warning.html", tailPad: 3.2 },
  { key: "s05", file: "ep01v6_s05_claude_deduction.html", tailPad: 3.2 },
];

const report = {};
let cursorStart = 0;

for (const item of FILES) {
  const html = fs.readFileSync("e:/temp/echo-1095/compositions/" + item.file, "utf8");
  const scripts = html.match(/<script>([\s\S]*?)<\/script>/g);
  const code = scripts[scripts.length - 1].replace(/<\/?script>/g, "");
  window.__timelines = {};
  eval(code);
  const compId = Object.keys(window.__timelines)[0];
  const ops = window.__timelines[compId]._ops;

  let maxEnd = 0;
  const events = [];
  for (const o of ops) {
    const dur = o.vars.duration || 0;
    const end = o.at + dur * ((o.vars.repeat || 0) + 1);
    if (end > maxEnd) maxEnd = end;

    if (o.vars.p === 1 && dur > 0.35 && o.vars.onUpdate) {
      events.push({ kind: "TYPING", start: Number(o.at.toFixed(3)), end: Number((o.at + dur).toFixed(3)), dur: Number(dur.toFixed(3)) });
    } else if (o.vars.k === 1 && dur > 0.3 && o.vars.onUpdate) {
      events.push({ kind: "THINK", start: Number(o.at.toFixed(3)), end: Number((o.at + dur).toFixed(3)), dur: Number(dur.toFixed(3)) });
    } else if (o.vars.q === 1 && dur > 0.3 && o.vars.onUpdate) {
      events.push({ kind: "TOOLCARD", start: Number(o.at.toFixed(3)), end: Number((o.at + dur).toFixed(3)), dur: Number(dur.toFixed(3)) });
    } else if (o.vars.s === 1 && dur > 0.3 && o.vars.onUpdate) {
      events.push({ kind: "STREAM", start: Number(o.at.toFixed(3)), end: Number((o.at + dur).toFixed(3)), dur: Number(dur.toFixed(3)) });
    } else if (o.vars.z === 1 && dur > 0.3 && o.vars.onUpdate) {
      events.push({ kind: "ZOOM", start: Number(o.at.toFixed(3)), end: Number((o.at + dur).toFixed(3)), dur: Number(dur.toFixed(3)) });
    } else if (typeof o.t === "string" && o.t !== "OBJ" && !o.t.startsWith("SET:")) {
      events.push({ kind: "TWEEN", target: o.t, start: Number(o.at.toFixed(3)), dur: Number(dur.toFixed(3)) });
    }
  }

  const duration = Math.ceil((maxEnd + item.tailPad) * 2) / 2;
  report[item.key] = {
    id: compId,
    file: item.file,
    start: cursorStart,
    duration,
    maxEnd: Number(maxEnd.toFixed(2)),
    events,
  };
  cursorStart = Number((cursorStart + duration).toFixed(2));
  console.log(`${item.key} | ${compId} | start=${report[item.key].start} | maxEnd=${maxEnd.toFixed(2)}s -> dur=${duration}s | events=${events.length}`);
}

const outPath = "e:/temp/echo-1095/assets/audio/ep01_v6_events.json";
fs.writeFileSync(outPath, JSON.stringify({ total_duration: cursorStart, scenes: report }, null, 2), "utf8");
console.log("TOTAL_DURATION:", cursorStart, "saved to", outPath);
