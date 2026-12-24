// Збірка low-fidelity макета Mini Issue Tracker через Figma Plugin API.
// Контракт: ../05_Figma_Brief_v1.0.md. Запуск: консоль Figma Design або власний development plugin.
// Скрипт очищає поточну сторінку, тому запускайте його лише в окремому файлі.
const REG = { family: 'Inter', style: 'Regular' };
const BOLD = { family: 'Inter', style: 'Semi Bold' };
await figma.loadFontAsync(REG);
await figma.loadFontAsync(BOLD);
const page = figma.currentPage;
[...page.children].forEach((n) => n.remove());
page.name = 'Mini Issue Tracker';

const rgb = (h) => ({ r: parseInt(h.slice(0, 2), 16) / 255, g: parseInt(h.slice(2, 4), 16) / 255, b: parseInt(h.slice(4), 16) / 255 });
const fill = (h) => [{ type: 'SOLID', color: rgb(h) }];
const INK = '1F1F1F', MUTED = '5C5C5C', LINE = 'BDBDBD', SOFT = 'EDEDED', WHITE = 'FFFFFF', OFF = '767676';

function text(value, { size = 14, bold = false, color = INK, name, width } = {}) {
  const t = figma.createText();
  t.fontName = bold ? BOLD : REG;
  t.fontSize = size;
  t.lineHeight = { unit: 'PERCENT', value: 145 };
  t.fills = fill(color);
  t.characters = value;
  if (name) t.name = name;
  if (width) { t.textAutoResize = 'HEIGHT'; t.resize(width, t.height); }
  return t;
}
function box(name, dir, { gap = 0, pad = [0, 0], bg, stroke, w, h, minH, align = 'MIN', main = 'MIN', radius = 0, dash } = {}, kids = [], node) {
  const f = node || figma.createFrame();
  f.name = name;
  f.layoutMode = dir;
  f.itemSpacing = gap;
  f.paddingTop = f.paddingBottom = pad[0];
  f.paddingLeft = f.paddingRight = pad[1];
  f.primaryAxisSizingMode = f.counterAxisSizingMode = 'AUTO';
  f.counterAxisAlignItems = align;
  f.primaryAxisAlignItems = main;
  f.fills = bg ? fill(bg) : [];
  if (stroke) { f.strokes = fill(stroke); f.strokeWeight = 1; if (dash) f.dashPattern = [6, 4]; }
  f.cornerRadius = radius;
  kids.forEach((k) => f.appendChild(k));
  if (w) { f.layoutSizingHorizontal = 'FIXED'; f.resize(w, f.height); }
  if (h) { f.layoutSizingVertical = 'FIXED'; f.resize(f.width, h); }
  if (minH) f.minHeight = minH;
  return f;
}
const fillW = (n) => { n.layoutSizingHorizontal = 'FILL'; return n; };
const add = (parent, node, stretch = true) => { parent.appendChild(node); return stretch ? fillW(node) : node; };

// ---------- локальні компоненти ----------
function variants(name, items) {
  const set = figma.combineAsVariants(items, page);
  set.name = name;
  set.layoutMode = 'HORIZONTAL';
  set.itemSpacing = 24;
  set.paddingTop = set.paddingBottom = set.paddingLeft = set.paddingRight = 24;
  set.primaryAxisSizingMode = set.counterAxisSizingMode = 'AUTO';
  set.fills = fill(WHITE);
  return set;
}
const comp = (name, dir, opt, kids) => box(name, dir, opt, kids, figma.createComponent());
const button = (state, bg, ink, stroke) =>
  comp(`State=${state}`, 'HORIZONTAL', { pad: [9, 18], bg, stroke, align: 'CENTER', main: 'CENTER', radius: 4 }, [text('Label', { bold: true, color: ink, name: 'Label' })]);
const ButtonSet = variants('Button', [button('Primary', INK, WHITE, INK), button('Secondary', WHITE, INK, INK), button('Disabled', SOFT, OFF, LINE)]);
const tab = (state, bold, bg, stroke) =>
  comp(`State=${state}`, 'HORIZONTAL', { pad: [9, 18], bg, stroke, radius: 4 }, [text('Label', { bold, name: 'Label', color: bold ? INK : MUTED })]);
const TabSet = variants('Tab', [tab('Active', true, SOFT, INK), tab('Inactive', false, WHITE, LINE)]);
const select = (state, bg, ink, stroke) => {
  const label = text('Value', { name: 'Label', color: ink });
  const c = comp(`State=${state}`, 'HORIZONTAL', { pad: [9, 12], bg, stroke, w: 220, main: 'SPACE_BETWEEN', radius: 4 }, [label, text('▾', { color: ink, name: 'Arrow' })]);
  return c;
};
const SelectSet = variants('Select', [select('Enabled', WHITE, INK, INK), select('Disabled', SOFT, OFF, LINE)]);
const input = (state, stroke) => {
  const c = comp(`State=${state}`, 'VERTICAL', { pad: [10, 12], bg: WHITE, stroke, w: 480, radius: 4 }, [text('Value', { name: 'Label' })]);
  if (state === 'Error') c.strokeWeight = 2;
  return c;
};
const InputSet = variants('Input', [input('Default', MUTED), input('Error', INK)]);
const COLS = [['ID', 110], ['Title', 0], ['Status', 140], ['Priority', 130], ['Assignee', 150]];
function rowOf(node, bold, bg) {
  const row = box('Issue Row', 'HORIZONTAL', { gap: 16, pad: [13, 16], bg, w: 1200, align: 'CENTER' }, [], node);
  COLS.forEach(([name, w]) => {
    const t = text(name, { name, bold, width: w || 200 });
    row.appendChild(t);
    if (!w) t.layoutSizingHorizontal = 'FILL';
  });
  row.strokes = fill(LINE);
  row.strokeWeight = 1;
  row.strokeTopWeight = row.strokeLeftWeight = row.strokeRightWeight = 0;
  return row;
}
const IssueRow = rowOf(figma.createComponent(), false, WHITE);
page.appendChild(IssueRow);
IssueRow.findOne((n) => n.name === 'Title').textDecoration = 'UNDERLINE';

const variant = (set, state) => set.children.find((c) => c.name === `State=${state}`);
function use(set, state, label, name) {
  const i = variant(set, state).createInstance();
  i.findOne((n) => n.name === 'Label').characters = label;
  i.name = name || label;
  return i;
}
const btn = (label, state = 'Primary', name) => use(ButtonSet, state, label, name);

// ---------- дані ----------
const NS = 'Not Set', UN = 'Unassigned';
const D = (id, title, status, priority, assignee, author, created, description) => ({ id, title, status, priority, assignee, author, created, description });
const ISSUES = [
  D('ISS-001', 'Application crashes after login', 'Open', 'Critical', 'Member A', 'Member B', '2026-12-14 09:20', 'The app closes right after a successful login.'),
  D('ISS-002', 'Comments load slowly in long threads', 'In Progress', 'High', 'Member B', 'Member A', '2026-12-15 11:05', 'Threads with more than 50 comments take several seconds.'),
  D('ISS-003', 'Saved description loses line breaks', 'Resolved', 'High', 'Member A', 'Lead', '2026-12-16 10:40', 'Line breaks entered in Description are missing after saving.'),
  D('ISS-004', 'Double click creates two issues', 'Closed', 'Critical', 'Member B', 'Member A', '2026-12-16 15:12', 'A quick double click on Create registers the issue twice.'),
  D('ISS-005', 'Typo in the Create form label', 'Open', 'Normal', UN, 'Member B', '2026-12-17 08:55', 'The label reads "Descripton".'),
  D('ISS-006', 'Long titles overlap the Status column', 'Open', NS, UN, 'Member A', '2026-12-18 13:30', 'Titles longer than 80 characters overlap the next column.'),
  D('ISS-007', 'Wrong author shown in details', 'Resolved', 'Critical', 'Lead', 'Member B', '2026-12-18 16:02', 'Details show the assignee name instead of the author.'),
  D('ISS-008', 'Help text is outdated', 'In Progress', 'Low', 'Member A', 'Lead', '2026-12-21 12:18', 'The help text still describes the old list layout.'),
];
const NEW = D('ISS-009', 'Status label is cut off', 'Open', NS, UN, 'Lead', '2026-12-24 10:00', 'On a narrow window the Status label shows only "In Pro".');
const important = (i) => ['High', 'Critical'].includes(i.priority) && i.status !== 'Closed';
const NEXT = { Open: ['In Progress'], 'In Progress': ['Resolved'], Resolved: ['In Progress', 'Closed'], Closed: [] };

// ---------- екрани ----------
const links = [];
const go = (node, action, frame) => links.push([node, action, frame]);
const screen = (name, kids = []) => {
  const f = box(name, 'VERTICAL', { bg: WHITE, stroke: LINE, w: 1280, minH: 800 });
  const bar = add(f, box('App Header', 'HORIZONTAL', { pad: [16, 40], bg: SOFT }, [text('Mini Issue Tracker', { size: 16, bold: true })]));
  bar.name = 'App Header';
  const body = add(f, box('Content', 'VERTICAL', { gap: 20, pad: [32, 40] }));
  kids.forEach((k) => add(body, k));
  return { f, body };
};
function list(name, issues, active) {
  const { f, body } = screen(name);
  const create = btn('Create Issue');
  add(body, box('Page Header', 'HORIZONTAL', { main: 'SPACE_BETWEEN', align: 'CENTER' }, [text('Issues List', { size: 24, bold: true }), create]));
  const all = use(TabSet, active === 'All' ? 'Active' : 'Inactive', 'All Issues');
  const imp = use(TabSet, active === 'Important' ? 'Active' : 'Inactive', 'Important Issues');
  add(body, box('Tabs', 'HORIZONTAL', { gap: 8 }, [all, imp]), false);
  const table = add(body, box('Issues', 'VERTICAL'));
  add(table, rowOf(figma.createFrame(), true, SOFT)).name = 'Table Header';
  const rows = {};
  issues.forEach((i) => {
    const r = add(table, IssueRow.createInstance());
    r.name = `Issue Row ${i.id}`;
    const set = (n, v) => { r.findOne((x) => x.name === n).characters = v; };
    set('ID', i.id); set('Title', i.title); set('Status', i.status); set('Priority', i.priority);
    set('Assignee', i.assignee === UN ? '' : i.assignee);
    rows[i.id] = r;
  });
  if (!issues.length) add(table, box('Empty State', 'VERTICAL', { gap: 8, pad: [56, 16], align: 'CENTER' }, [text('No issues yet', { size: 18, bold: true }), text('Create the first issue to start tracking.', { color: MUTED })]));
  return { f, create, all, imp, rows };
}
function field(label, value, error, h) {
  const b = box(label, 'VERTICAL', { gap: 6 }, [text(label, { bold: true })]);
  const i = add(b, use(InputSet, error ? 'Error' : 'Default', value || ' ', `${label} input`));
  if (h) i.minHeight = h;
  if (error) add(b, text(`! ${error}`, { bold: true, name: `${label} error` }));
  return { b, i };
}
function modal(name, title, desc, eTitle, eDesc) {
  const f = box(name, 'VERTICAL', { gap: 20, pad: [28, 32], bg: WHITE, stroke: INK, w: 560, radius: 6 });
  add(f, text('Create Issue', { size: 20, bold: true }));
  const t = field('Title (required)', title, eTitle);
  const d = field('Description (required)', desc, eDesc, 110);
  add(f, t.b); add(f, d.b);
  const cancel = btn('Cancel', 'Secondary'), create = btn('Create');
  add(f, box('Actions', 'HORIZONTAL', { gap: 12, main: 'MAX' }, [cancel, create]));
  return { f, t: t.i, d: d.i, cancel, create };
}
function control(label, value, { enabled, options = [], open, pending, hint }) {
  const b = box(`${label} control`, 'VERTICAL', { gap: 6 }, [text(label, { bold: true })]);
  const line = add(b, box('Row', 'HORIZONTAL', { gap: 8, align: 'CENTER' }));
  const sel = add(line, use(SelectSet, enabled ? 'Enabled' : 'Disabled', pending || value, `${label} select`));
  const apply = add(line, btn('Apply', pending ? 'Primary' : 'Disabled', `Apply ${label}`), false);
  const opts = {};
  if (open) {
    const l = add(b, box(`${label} options`, 'VERTICAL', { bg: WHITE, stroke: INK, radius: 4 }));
    options.forEach((o) => { opts[o] = add(l, box(`Option ${o}`, 'HORIZONTAL', { pad: [9, 12] }, [text(o)])); });
  }
  if (hint) add(b, text(hint, { size: 13, color: MUTED, name: 'Hint' }));
  return { b, sel, apply, opts };
}
function commentBlock(entries, state) {
  const b = box('Comments', 'VERTICAL', { gap: 14 }, [text('Comments', { size: 16, bold: true })]);
  entries.forEach(([who, when, what]) => add(b, box('Comment', 'VERTICAL', { gap: 4, pad: [10, 12], bg: SOFT, radius: 4 }, [text(`${who}, ${when}`, { size: 13, color: MUTED }), text(what)])));
  if (!entries.length) add(b, text('No comments yet', { color: MUTED }));
  const errors = { validation: 'Comment text is required', failure: 'Comment was not saved. Try again.' };
  const typed = { typed: 'I can reproduce this.', failure: 'I can reproduce this.' };
  const c = field('Comment', typed[state] || '', errors[state], 72);
  add(b, c.b);
  const send = add(b, btn('Add Comment', 'Secondary'), false);
  return { b, input: c.i, send };
}
function details(name, i, actor, o = {}) {
  const { f, body } = screen(name);
  const ret = add(body, text('← Return to Issues List', { name: 'Return to Issues List' }), false);
  ret.textDecoration = 'UNDERLINE';
  add(body, text(`${i.id}  ${i.title}`, { size: 24, bold: true, name: 'Title' }));
  const cols = add(body, box('Columns', 'HORIZONTAL', { gap: 48 }));
  const left = add(cols, box('Main', 'VERTICAL', { gap: 28 }));
  const right = add(cols, box('Side', 'VERTICAL', { gap: 20, w: 360 }), false);
  right.layoutSizingHorizontal = 'FIXED';
  const desc = add(left, box('Description', 'VERTICAL', { gap: 6 }, [text('Description', { size: 16, bold: true })]));
  add(desc, text(i.description));
  const com = commentBlock(o.comments || [], o.cstate);
  add(left, com.b);
  const lead = actor === 'Lead', mine = i.assignee === actor, next = NEXT[i.status];
  const statusHint = i.status === 'Closed' ? 'Closed is the final status.' : i.assignee === UN ? 'Assign the issue before changing its status.' : mine ? '' : 'Only the current assignee can change status.';
  const leadHint = lead ? '' : 'Only Team Lead can change this.';
  const st = control('Status', i.status, { enabled: mine && next.length > 0, options: next, open: o.open === 'Status', pending: o.pending?.Status, hint: statusHint });
  const pr = control('Priority', i.priority, { enabled: lead, options: ['Low', 'Normal', 'High', 'Critical'], open: o.open === 'Priority', pending: o.pending?.Priority, hint: leadHint });
  const as = control('Assignee', i.assignee, { enabled: lead, options: ['Member A', 'Member B', 'Lead'], open: o.open === 'Assignee', pending: o.pending?.Assignee, hint: leadHint });
  [st, pr, as].forEach((c) => add(right, c.b));
  [['Author', i.author], ['Created at', i.created]].forEach(([k, v]) => add(right, box(k, 'VERTICAL', { gap: 2 }, [text(k, { bold: true }), text(v)])));
  return { f, ret, st, pr, as, com };
}

// ---------- розміщення ----------
let y = 0;
function band(title, note, frames, gap = 80) {
  const s = figma.createSection();
  s.name = title;
  s.fills = fill('F7F7F7');
  const caption = text(note, { size: 20, color: MUTED, width: 1280 });
  s.appendChild(caption);
  caption.x = 80; caption.y = 60;
  let x = 80, h = 0;
  const top = 180 + caption.height;
  frames.forEach((f) => { s.appendChild(f); f.x = x; f.y = top; x += f.width + gap; h = Math.max(h, f.height); });
  s.resizeWithoutConstraints(Math.max(x - gap + 80, 1440), top + h + 80);
  s.x = 0; s.y = y;
  y += s.height + 160;
  return s;
}

// S-01
const s01 = screen('S-01 Authentication boundary');
add(s01.body, box('Boundary', 'VERTICAL', { gap: 8, pad: [80, 24], stroke: MUTED, dash: true, align: 'CENTER' }, [text('Authentication entry: mechanism TBD', { size: 18, bold: true })]));

// Основний сценарій, Lead
const A = list('S-02-A All Issues', ISSUES, 'All');
const B = list('S-02-B Important Issues', ISSUES.filter(important), 'Important');
const C = list('S-02-C Empty', [], 'All');
const M = modal('M-01 Create Issue', '', '');
const M0 = modal('M-01 Create Issue / both fields missing', '', '', 'Title is required', 'Description is required');
const M1 = modal('M-01 Create Issue / Title missing', '', NEW.description, 'Title is required');
const M2 = modal('M-01 Create Issue / Description missing', NEW.title, '', null, 'Description is required');
const MF = modal('M-01 Create Issue / filled', NEW.title, NEW.description);
// Ті самі стани, відкриті з Important: після створення Return веде у Important (D-07).
const I = modal('M-01 Create Issue (from Important)', '', '');
const I0 = modal('M-01 Create Issue / both fields missing (from Important)', '', '', 'Title is required', 'Description is required');
const IF = modal('M-01 Create Issue / filled (from Important)', NEW.title, NEW.description);
const det = {};
ISSUES.forEach((i) => { det[i.id] = details(`S-03 Issue Details ${i.id}`, i, 'Lead', i.id === 'ISS-003' ? { comments: [['Member A', '2026-12-17 09:15', 'Fixed, please check.']] } : {}); });

const n0 = NEW, n1 = { ...n0, assignee: 'Member B' }, n2 = { ...n1, priority: 'High' };
const createFlow = (tag) => ({
  a: details(`S-03 ISS-009 created${tag}`, n0, 'Lead'),
  aOpen: details(`S-03 ISS-009 Assignee options${tag}`, n0, 'Lead', { open: 'Assignee' }),
  aPick: details(`S-03 ISS-009 Assignee selected${tag}`, n0, 'Lead', { pending: { Assignee: 'Member B' } }),
  b: details(`S-03 ISS-009 Assignee applied${tag}`, n1, 'Lead'),
  bOpen: details(`S-03 ISS-009 Priority options${tag}`, n1, 'Lead', { open: 'Priority' }),
  bPick: details(`S-03 ISS-009 Priority selected${tag}`, n1, 'Lead', { pending: { Priority: 'High' } }),
  c: details(`S-03 ISS-009 Priority applied${tag}`, n2, 'Lead'),
});
const N = createFlow(''), NI = createFlow(' (from Important)');
const N1 = details('S-03 ISS-009 opened from list, assigned', n1, 'Lead');
const N2 = details('S-03 ISS-009 opened from list, High', n2, 'Lead');
const A0 = list('S-02-A after create', [...ISSUES, n0], 'All');
const A1 = list('S-02-A after assignment', [...ISSUES, n1], 'All');
const A2 = list('S-02-A after priority', [...ISSUES, n2], 'All');
const B2 = list('S-02-B after priority', [...ISSUES, n2].filter(important), 'Important');
const B0 = list('S-02-B after create', ISSUES.filter(important), 'Important');
const B1 = list('S-02-B after assignment', ISSUES.filter(important), 'Important');

// Коментарі, ISS-005 (є лише в All Issues)
const i5 = ISSUES[4];
const commentFlow = (tag) => ({
  bad: details(`S-03 ISS-005 comment validation${tag}`, i5, 'Lead', { cstate: 'validation' }),
  typed: details(`S-03 ISS-005 comment typed${tag}`, i5, 'Lead', { cstate: 'typed' }),
  saved: details(`S-03 ISS-005 comment saved${tag}`, i5, 'Lead', { comments: [['Lead', '2026-12-24 10:05', 'I can reproduce this.']] }),
});
const K = commentFlow('');
const failure = details('S-03 ISS-005 comment save failed', i5, 'Lead', { cstate: 'failure' });
// Для списків, у яких уже є ISS-009: Return веде у той самий список, а не в початковий.
const later = [[A0, 'created'], [A1, 'assigned'], [A2, 'prioritized']].map(([l, tag]) => ({ l, ready: details(`S-03 ISS-005 (ISS-009 ${tag})`, i5, 'Lead'), ...commentFlow(` (ISS-009 ${tag})`) }));

// Member A закриває ISS-003
const i3 = ISSUES[2], i3c = { ...i3, status: 'Closed' };
const closedSet = ISSUES.map((i) => (i.id === 'ISS-003' ? i3c : i));
const note3 = [['Member A', '2026-12-17 09:15', 'Fixed, please check.']];
const F = {
  B: list('S-02-B Important Issues (Member A)', ISSUES.filter(important), 'Important'),
  A: list('S-02-A All Issues (Member A)', ISSUES, 'All'),
  B2: list('S-02-B after closing (Member A)', closedSet.filter(important), 'Important'),
  A2: list('S-02-A after closing (Member A)', closedSet, 'All'),
};

const closeFlow = (tag) => ({
  d: details(`S-03 ISS-003 (Member A${tag})`, i3, 'Member A', { comments: note3 }),
  open: details(`S-03 ISS-003 Status options (Member A${tag})`, i3, 'Member A', { comments: note3, open: 'Status' }),
  pick: details(`S-03 ISS-003 Status selected (Member A${tag})`, i3, 'Member A', { comments: note3, pending: { Status: 'Closed' } }),
  done: details(`S-03 ISS-003 Closed (Member A${tag})`, i3c, 'Member A', { comments: note3 }),
});
const FI = closeFlow(''), FA = closeFlow(', from All');

// ---------- REF-01 ----------
function table(title, head, rows, widths) {
  const t = box(title, 'VERTICAL', { gap: 12 }, [text(title, { size: 18, bold: true })]);
  const g = box('Table', 'VERTICAL', { stroke: LINE });
  t.appendChild(g);
  [head, ...rows].forEach((r, n) => g.appendChild(box(n ? 'Row' : 'Head', 'HORIZONTAL', { gap: 16, pad: [10, 14], bg: n ? WHITE : SOFT }, r.map((c, k) => text(c, { bold: !n || !k, width: widths[k] })))));
  return t;
}
const sample = (title, node) => box(title, 'VERTICAL', { gap: 8, w: 360 }, [text(title, { size: 13, color: MUTED, width: 360 }), node]);
const ref = box('REF-01 State reference (review notes, not product UI)', 'VERTICAL', { gap: 48, pad: [48, 48], bg: WHITE, stroke: LINE });
ref.appendChild(table('Permissions [US-03; BR-06; AC-07.4; D-04; D-05]', ['Action', 'Member, not assignee', 'Member, assignee', 'Lead, not assignee', 'Lead, assignee'], [
  ['View, create, comment', 'Enabled', 'Enabled', 'Enabled', 'Enabled'],
  ['Assignee', 'Disabled', 'Disabled', 'Enabled', 'Enabled'],
  ['Priority', 'Disabled', 'Disabled', 'Enabled', 'Enabled'],
  ['Status', 'Disabled', 'Enabled if a next status exists', 'Disabled', 'Enabled if a next status exists'],
], [200, 200, 240, 200, 240]));
ref.appendChild(table('Status transitions [BR-08.1]', ['From \\ To', 'Open', 'In Progress', 'Resolved', 'Closed'], [
  ['Open', 'current', 'allowed', 'no', 'no'],
  ['In Progress', 'no', 'current', 'allowed', 'no'],
  ['Resolved', 'no', 'allowed', 'current', 'allowed'],
  ['Closed', 'no', 'no', 'no', 'current'],
], [200, 200, 240, 200, 240]));
ref.appendChild(table('Important = (High or Critical) and status is not Closed [AC-08.1 to 08.4; BR-09.1]', ['Issue', 'Status', 'Priority', 'Important', 'Why'], [
  ['ISS-003', 'Resolved', 'High', 'Yes', 'Resolved is not Closed'],
  ['ISS-004', 'Closed', 'Critical', 'No', 'Closed is always excluded'],
  ['ISS-005', 'Open', 'Normal', 'No', 'Priority is below High'],
  ['ISS-006', 'Open', 'Not Set', 'No', 'Not Set is the absence of a priority'],
], [200, 200, 240, 200, 240]));
const ctx = (title, status, enabled, lead, hint) => {
  const b = box('Controls', 'VERTICAL', { gap: 14, w: 360 });
  add(b, control('Status', status, { enabled, options: NEXT[status], open: enabled, hint }).b);
  add(b, control('Priority', 'High', { enabled: lead, hint: lead ? '' : 'Only Team Lead can change this.' }).b);
  add(b, control('Assignee', title.includes('Lead, assignee') ? 'Lead' : title.includes('Member A, assignee') ? 'Member A' : 'Member B', { enabled: lead, hint: lead ? '' : 'Only Team Lead can change this.' }).b);
  return sample(title, b);
};
const ONLY = 'Only the current assignee can change status.';
const refRow = (title, kids) => ref.appendChild(box(title, 'VERTICAL', { gap: 16 }, [text(title, { size: 18, bold: true }), box('Examples', 'HORIZONTAL', { gap: 40 }, kids)]));
refRow('Role and assignee contexts, status In Progress', [
  ctx('Member A, not assignee; ISS-002', 'In Progress', false, false, ONLY),
  ctx('Member A, assignee; sample issue', 'In Progress', true, false),
  ctx('Lead, not assignee; ISS-002', 'In Progress', false, true, ONLY),
  ctx('Lead, assignee; sample issue', 'In Progress', true, true),
]);
refRow('All four statuses for the current assignee', Object.keys(NEXT).map((s) => {
  const c = control('Status', s, { enabled: NEXT[s].length > 0, options: NEXT[s], open: NEXT[s].length > 0, hint: NEXT[s].length ? '' : 'Closed is the final status.' });
  const w = box('Status', 'VERTICAL', { w: 360 }); add(w, c.b);
  return sample(`${s}: ${NEXT[s].join(', ') || 'no next status'}`, w);
}));
refRow('Comment states [AC-06.1 to 06.5]', [['Ready', [], ''], ['Validation, nothing created', [], 'validation'], ['Saved', [['Lead', '2026-12-24 10:05', 'I can reproduce this.']], ''], ['Save failed, no saved entry', [], 'failure']].map(([t, e, s]) => {
  const w = box('Comments', 'VERTICAL', { w: 360 }); add(w, commentBlock(e, s).b);
  return sample(t, w);
}));

// ---------- секції ----------
band('1. Canonical screens', 'Canonical screens. Actor: Lead. Data in all lists comes from the same eight issues.', [s01.f, A.f, B.f, C.f, det['ISS-003'].f]);
band('2. M-01 states', 'One modal, five states. Create with an empty field never creates an issue.', [M.f, M0.f, M1.f, M2.f, MF.f]);
band('3. S-03 for other issues', 'Same screen S-03 with data of the opened issue. Actor: Lead. ISS-007 is assigned to Lead, so Status is enabled there.', ISSUES.filter((i) => i.id !== 'ISS-003').map((i) => det[i.id].f));
band('4. Flow: new issue', 'Actor: Lead. Create, assign Member B, set High. Prepared results, nothing is saved.', [...Object.values(N), N1, N2].map((d) => d.f));
band('5. Lists after the new issue', 'ISS-009 appears in Important only after its priority becomes High.', [A0.f, B0.f, A1.f, B1.f, A2.f, B2.f]);
band('6. Flow: comments', 'Actor: Lead, ISS-005. Empty comment, saved comment, failed save (static example).', [K.bad, K.typed, K.saved, failure].map((d) => d.f));
band('7. Flow: closing an issue', 'Actor: Member A, assignee of ISS-003. After closing, ISS-003 leaves Important.', [F.B.f, F.A.f, ...Object.values(FI).map((d) => d.f), F.B2.f, F.A2.f, ...Object.values(FA).map((d) => d.f)]);
band('8. Flow: new issue started from Important', 'Same steps as in section 4. Return leads to Important [D-07].', [I, I0, IF, ...Object.values(NI)].map((d) => d.f));
band('9. Flow: comments after the new issue', 'Same steps as in section 6. Return leads to the list that already contains ISS-009.', later.flatMap((k) => [k.ready, k.bad, k.typed, k.saved]).map((d) => d.f));
band('REF-01', 'Review notes for the developer. Not part of the product UI.', [ref]);
band('Local components', 'Reusable components used by every screen.', [ButtonSet, TabSet, SelectSet, InputSet, IssueRow]);

// ---------- переходи ----------
const NAV = 'NAVIGATE', OVER = 'OVERLAY', SWAP = 'SWAP';
[[A, A, B], [B, A, B], [A0, A0, B0], [B0, A0, B0], [A1, A1, B1], [B1, A1, B1], [A2, A2, B2], [B2, A2, B2], [F.A, F.A, F.B], [F.B, F.A, F.B], [F.A2, F.A2, F.B2], [F.B2, F.A2, F.B2]].forEach(([l, a, b]) => {
  if (l !== a) go(l.all, NAV, a.f);
  if (l !== b) go(l.imp, NAV, b.f);
});
go(A.create, OVER, M.f); go(B.create, OVER, I.f);
[A, B, A0, B0, A1, B1, A2, B2].forEach((l) => ISSUES.forEach((i) => l.rows[i.id] && !(i.id === 'ISS-005' && later.some((k) => k.l === l)) && go(l.rows[i.id], NAV, det[i.id].f)));
go(A0.rows['ISS-009'], NAV, N.a.f); go(A1.rows['ISS-009'], NAV, N1.f);
[A2, B2].forEach((l) => go(l.rows['ISS-009'], NAV, N2.f));
ISSUES.forEach((i) => go(det[i.id].ret, 'BACK'));
[N1, N2].forEach((d) => go(d.ret, 'BACK'));
[M, M0, M1, M2, MF, I, I0, IF].forEach((m) => go(m.cancel, 'CLOSE'));
[[M, MF], [M0, MF], [M1, MF], [M2, MF], [I, IF], [I0, IF]].forEach(([m, full]) => [m.t, m.d].forEach((x) => go(x, SWAP, full.f)));
// Figma не дозволяє перехід кадру на самого себе: у станах з помилками Create лишає той самий стан.
go(M.create, SWAP, M0.f); go(I.create, SWAP, I0.f); go(MF.create, NAV, N.a.f); go(IF.create, NAV, NI.a.f);
[[N, A0, A1, A2], [NI, B0, B1, B2]].forEach(([n, l0, l1, l2]) => {
  [n.a, n.aOpen, n.aPick].forEach((d) => go(d.ret, NAV, l0.f));
  [n.b, n.bOpen, n.bPick].forEach((d) => go(d.ret, NAV, l1.f));
  go(n.c.ret, NAV, l2.f);
  go(n.a.as.sel, NAV, n.aOpen.f); go(n.aOpen.as.opts['Member B'], NAV, n.aPick.f); go(n.aOpen.as.sel, NAV, n.a.f); go(n.aPick.as.apply, NAV, n.b.f);
  go(n.b.pr.sel, NAV, n.bOpen.f); go(n.bOpen.pr.opts.High, NAV, n.bPick.f); go(n.bOpen.pr.sel, NAV, n.b.f); go(n.bPick.pr.apply, NAV, n.c.f);
});
[{ l: A, ready: det['ISS-005'], ...K }, ...later].forEach((k) => {
  if (k.l !== A) { go(k.l.rows['ISS-005'], NAV, k.ready.f); go(k.ready.ret, 'BACK'); }
  go(k.ready.com.send, NAV, k.bad.f); go(k.ready.com.input, NAV, k.typed.f);
  go(k.bad.com.input, NAV, k.typed.f); go(k.typed.com.send, NAV, k.saved.f);
  [k.bad, k.typed, k.saved].forEach((d) => go(d.ret, NAV, k.l.f));
});
[[F.B, FI, F.B2], [F.A, FA, F.A2]].forEach(([l, x, after]) => {
  go(l.rows['ISS-003'], NAV, x.d.f);
  go(x.d.st.sel, NAV, x.open.f); go(x.open.st.opts.Closed, NAV, x.pick.f); go(x.open.st.sel, NAV, x.d.f); go(x.pick.st.apply, NAV, x.done.f);
  [x.d, x.open, x.pick].forEach((d) => go(d.ret, NAV, l.f)); go(x.done.ret, NAV, after.f);
});

for (const [node, kind, frame] of links) {
  const action = kind === 'BACK' || kind === 'CLOSE' ? { type: kind } : { type: 'NODE', destinationId: frame.id, navigation: kind, transition: null, preserveScrollPosition: false };
  await node.setReactionsAsync([{ trigger: { type: 'ON_CLICK' }, actions: [action] }]);
}
page.flowStartingPoints = [{ nodeId: A.f.id, name: 'Lead: create, assign, prioritize, comment' }, { nodeId: F.B.f.id, name: 'Member A: close ISS-003' }];
page.prototypeBackgrounds = fill('8C8C8C');
figma.viewport.scrollAndZoomIntoView(page.children);
return { sections: page.children.length, frames: page.children.flatMap((s) => s.children).length, links: links.length };
