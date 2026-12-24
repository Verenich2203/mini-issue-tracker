// Обхід усіх досяжних станів прототипу за реальними reactions у Figma (з історією для BACK).
// Запуск: консоль Figma Design після build.js.
const frames = figma.currentPage.children.flatMap((s) => s.children).filter((f) => f.type === 'FRAME');
const byId = new Map(frames.map((f) => [f.id, f]));
const isList = (n) => n.startsWith('S-02');
const tabOf = (n) => (n.startsWith('S-02-B') ? 'Important' : 'All');
// Стан ISS-009: 0 створено, 1 призначено, 2 пріоритет High; null, якщо кадр про неї нічого не каже.
const level = (n) => {
  if (isList(n)) return n.includes('after create') ? 0 : n.includes('after assignment') ? 1 : n.includes('after priority') ? 2 : null;
  if (!n.startsWith('S-03 ISS-009')) return null;
  if (/Priority applied|High/.test(n)) return 2;
  return /Assignee applied|Priority|assigned/.test(n) ? 1 : 0;
};
const edges = new Map(frames.map((f) => [f.id, f.findAll((n) => 'reactions' in n && n.reactions.length > 0).flatMap((n) => n.reactions.flatMap((r) => r.actions.map((a) => ({ label: n.name, a }))))]));
const allLists = frames.filter((f) => isList(f.name));
const problems = new Set();
let states = 0;
for (const start of figma.currentPage.flowStartingPoints) {
  // стан: кадр, оверлей, історія (до 4 кадрів), вкладка, чи існує ISS-009
  const queue = [{ cur: start.nodeId, over: null, hist: [], tab: tabOf(byId.get(start.nodeId).name), nine: null }];
  const seen = new Set();
  while (queue.length) {
    const s = queue.pop();
    const key = JSON.stringify(s);
    if (seen.has(key)) continue;
    seen.add(key);
    const out = edges.get(s.over || s.cur);
    if (!out.length) problems.add(`dead end: ${byId.get(s.over || s.cur).name}`);
    for (const { label, a } of out) {
      const n = { ...s, hist: [...s.hist] };
      if (a.type === 'CLOSE') n.over = null;
      else if (a.type === 'BACK') { if (!n.hist.length) continue; n.cur = n.hist.pop(); }
      else if (a.navigation === 'OVERLAY' || a.navigation === 'SWAP') n.over = a.destinationId;
      else { n.hist = [...n.hist, n.cur].slice(-4); n.cur = a.destinationId; n.over = null; }
      const from = byId.get(s.over || s.cur).name, to = byId.get(n.cur);
      if (label === 'Return to Issues List') {
        if (!isList(to.name)) problems.add(`return not to list: ${from} -> ${to.name}`);
        else if (tabOf(to.name) !== s.tab) problems.add(`return changes tab: ${from} -> ${to.name}`);
      }
      if (to.name.startsWith('S-03 ISS-009')) {
        if (n.nine !== null && level(to.name) < n.nine) problems.add(`ISS-009 went back: ${from} -> ${to.name}`);
        n.nine = level(to.name);
      }
      if (isList(to.name)) {
        n.tab = tabOf(to.name);
        if (level(to.name) !== n.nine) problems.add(`list does not match ISS-009: ${from} -> ${to.name}`);
      }
      if (label.startsWith('Issue Row')) { const id = label.slice(10); if (!to.name.includes(id)) problems.add(`wrong issue: ${label} -> ${to.name}`); }
      queue.push(n);
    }
  }
  states += seen.size;
}
const reach = new Set();
const q = figma.currentPage.flowStartingPoints.map((p) => p.nodeId);
while (q.length) { const i = q.pop(); if (reach.has(i)) continue; reach.add(i); edges.get(i).forEach(({ a }) => a.destinationId && q.push(a.destinationId)); }
return { frames: frames.length, lists: allLists.length, links: [...edges.values()].flat().length, states, problems: [...problems], staticFrames: frames.filter((f) => !reach.has(f.id)).map((f) => f.name) };
