// A small stand-in for the Claude dashboard runtime, so the dashboard pages run as plain HTML.
// It covers what these pages use: data, calc, params, onData, draw and colors.
// Datasets come from window.__DASH_DATA (rows by dataset id); filter defaults from window.__DASH_PARAMS.
window.dash = (() => {
  const files = window.__DASH_DATA || {};
  const defaults = { ...(window.__DASH_PARAMS || {}) };
  let params = { ...defaults };
  const calcs = {};
  const cache = {};
  const draws = [];
  const listeners = [];
  let started = false;
  let queued = false;

  function clearCache() { for (const k in cache) delete cache[k]; }
  function data(id) {
    if (files[id]) return { status: 'ok', data: files[id], refreshing: false, truncated: false };
    const c = calcs[id];
    if (c) {
      if (!(id in cache)) cache[id] = c.fn(...c.inputs.map((i) => data(i).data));
      return { status: 'ok', data: cache[id], refreshing: false, truncated: false };
    }
    return { status: 'missing', data: [], message: 'No dataset named ' + id };
  }
  function runDraw(name, fn, el) {
    try {
      if (typeof fn === 'function') fn(el);
      else {
        if (!el.__made) el.__made = fn.mount ? fn.mount(el) : null;
        if (fn.update) fn.update(el, el.__made);
      }
    } catch (e) { console.error('Drawing "' + name + '" failed:', e); }
  }
  function runAll() {
    queued = false;
    listeners.forEach((f) => { try { f(); } catch (e) { console.error(e); } });
    draws.forEach(([name, fn]) => document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => runDraw(name, fn, el)));
  }
  function schedule() { if (started && !queued) { queued = true; requestAnimationFrame(runAll); } }

  const api = {
    colors: ['var(--dash-c0)', 'var(--dash-c1)', 'var(--dash-c2)', 'var(--dash-c3)', 'var(--dash-c4)', 'var(--dash-c5)'],
    data,
    calc(id, o) { calcs[id] = o; },
    loader() {},
    params: () => ({ ...params }),
    setParams(p) { params = { ...params, ...p }; clearCache(); schedule(); },
    resetParams() { params = { ...defaults }; clearCache(); schedule(); },
    onData(fn) { listeners.push(fn); if (started) fn(); },
    draw(name, fn) {
      if (fn === undefined) {
        const hit = draws.find(([n]) => n === name);
        if (hit) document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => runDraw(name, hit[1], el));
        return;
      }
      draws.push([name, fn]);
    },
    refresh() {},
    setLink() {},
    _start() {
      started = true;
      runAll();
      let lastW = 0;
      new ResizeObserver((entries) => {
        const w = Math.round(entries[0].contentRect.width);
        if (w !== lastW) { lastW = w; schedule(); }
      }).observe(document.getElementById('dash-root'));
    },
  };
  return api;
})();
