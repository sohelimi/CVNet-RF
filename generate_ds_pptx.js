const pptxgen = require("pptxgenjs");
const path = require("path");

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "Python Data Structures";
pres.author = "Sohel";

// ── Palette ──────────────────────────────────────────────────────────────────
const C = {
  navy:      "0D1B3E",
  blue:      "1A56A0",
  skyBlue:   "3B82F6",
  ice:       "DBEAFE",
  white:     "FFFFFF",
  offWhite:  "F5F7FA",
  lightGray: "E8EEF8",
  textDark:  "0D1B3E",
  textMid:   "334155",
  textLight: "64748B",
  green:     "166534",
  greenBg:   "DCFCE7",
  amber:     "92400E",
  amberBg:   "FEF3C7",
  red:       "991B1B",
  redBg:     "FEE2E2",
  purple:    "581C87",
  purpleBg:  "F3E8FF",
  teal:      "134E4A",
  tealBg:    "CCFBF1",
};

const makeShadow = () => ({ type: "outer", blur: 8, offset: 3, angle: 135, color: "000000", opacity: 0.10 });

// ── Helpers ───────────────────────────────────────────────────────────────────
function titleBar(slide, text, subtitle) {
  // Dark top bar
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 10, h: 1.05,
    fill: { color: C.navy }, line: { color: C.navy }
  });
  slide.addText(text, {
    x: 0.45, y: 0.08, w: 9.1, h: 0.7,
    fontSize: 22, bold: true, color: C.white, fontFace: "Calibri", margin: 0
  });
  if (subtitle) {
    slide.addText(subtitle, {
      x: 0.45, y: 0.72, w: 9.1, h: 0.28,
      fontSize: 11, color: "CADCFC", fontFace: "Calibri", margin: 0
    });
  }
}

function card(slide, x, y, w, h, title, titleColor, titleBg, items) {
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h,
    fill: { color: C.white }, line: { color: C.lightGray, pt: 1 },
    shadow: makeShadow()
  });
  // Colored header strip
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h: 0.32,
    fill: { color: titleBg }, line: { color: titleBg }
  });
  slide.addText(title, {
    x: x + 0.12, y: y + 0.04, w: w - 0.24, h: 0.26,
    fontSize: 10.5, bold: true, color: titleColor, fontFace: "Calibri", margin: 0
  });
  // Items
  const rows = items.map((it, i) => ({
    text: it,
    options: { bullet: true, breakLine: i < items.length - 1, fontSize: 8.5, color: C.textMid, fontFace: "Calibri" }
  }));
  slide.addText(rows, {
    x: x + 0.12, y: y + 0.38, w: w - 0.24, h: h - 0.48,
    valign: "top", fontFace: "Calibri"
  });
}

function codeBox(slide, x, y, w, h, lines) {
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h,
    fill: { color: "F1F5F9" }, line: { color: "CBD5E1", pt: 1 }
  });
  const rows = lines.map((l, i) => ({
    text: l,
    options: { breakLine: i < lines.length - 1, fontSize: 8, color: C.textDark, fontFace: "Courier New" }
  }));
  slide.addText(rows, { x: x + 0.1, y: y + 0.08, w: w - 0.2, h: h - 0.16, valign: "top", margin: 0 });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 1 — Title
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.navy };

  // Large accent rectangle (right side decorative panel)
  s.addShape(pres.shapes.RECTANGLE, {
    x: 6.8, y: 0, w: 3.2, h: 5.625,
    fill: { color: "0A1628" }, line: { color: "0A1628" }
  });
  // Horizontal accent line
  s.addShape(pres.shapes.RECTANGLE, {
    x: 6.8, y: 0, w: 0.06, h: 5.625,
    fill: { color: C.skyBlue }, line: { color: C.skyBlue }
  });

  // Main title
  s.addText("Python", {
    x: 0.6, y: 0.9, w: 6.0, h: 0.9,
    fontSize: 52, bold: true, color: C.white, fontFace: "Calibri", margin: 0
  });
  s.addText("Data Structures", {
    x: 0.6, y: 1.75, w: 6.0, h: 0.9,
    fontSize: 52, bold: true, color: C.skyBlue, fontFace: "Calibri", margin: 0
  });
  s.addText("Playbook", {
    x: 0.6, y: 2.62, w: 6.0, h: 0.65,
    fontSize: 34, bold: false, color: "CADCFC", fontFace: "Calibri", margin: 0
  });

  // Divider line
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.6, y: 3.42, w: 2.8, h: 0.05,
    fill: { color: C.skyBlue }, line: { color: C.skyBlue }
  });

  s.addText("15 Structures  •  Key Methods  •  Quick Decision Guide", {
    x: 0.6, y: 3.6, w: 6.0, h: 0.4,
    fontSize: 12, color: "94A3B8", fontFace: "Calibri", margin: 0
  });

  // Right panel labels
  const tags = ["list  tuple  str", "dict  set  frozenset", "deque  heapq", "Counter  defaultdict", "namedtuple  dataclass", "array  bytearray"];
  tags.forEach((t, i) => {
    s.addText(t, {
      x: 7.05, y: 0.55 + i * 0.75, w: 2.7, h: 0.55,
      fontSize: 10, color: i % 2 === 0 ? "CADCFC" : "7EB8F7",
      fontFace: "Courier New", align: "center", margin: 0
    });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 2 — Agenda
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Agenda", "What we'll cover");

  const sections = [
    ["01", "Built-in Sequences",    "list · tuple · str",                      C.blue,   C.ice],
    ["02", "Mappings & Sets",        "dict · set · frozenset",                  C.green,  C.greenBg],
    ["03", "collections Module",     "deque · defaultdict · Counter · OrderedDict · namedtuple", C.purple, C.purpleBg],
    ["04", "Specialized Structures", "heapq · dataclass · array · bytearray",   C.amber,  C.amberBg],
    ["05", "Comparison Table",       "All 15 structures side-by-side",          C.teal,   C.tealBg],
    ["06", "Decision Guide",         "How to pick the right structure",         C.red,    C.redBg],
  ];

  sections.forEach(([num, title, sub, col, bg], i) => {
    const x = i < 3 ? 0.4 : 5.15;
    const y = 1.25 + (i % 3) * 1.32;

    s.addShape(pres.shapes.RECTANGLE, {
      x, y, w: 4.45, h: 1.12,
      fill: { color: C.white }, line: { color: bg, pt: 2 },
      shadow: makeShadow()
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x, y, w: 0.55, h: 1.12,
      fill: { color: bg }, line: { color: bg }
    });
    s.addText(num, {
      x: x + 0.03, y: y + 0.28, w: 0.49, h: 0.55,
      fontSize: 18, bold: true, color: col, fontFace: "Calibri", align: "center", margin: 0
    });
    s.addText(title, {
      x: x + 0.65, y: y + 0.1, w: 3.7, h: 0.38,
      fontSize: 12, bold: true, color: C.textDark, fontFace: "Calibri", margin: 0
    });
    s.addText(sub, {
      x: x + 0.65, y: y + 0.52, w: 3.7, h: 0.45,
      fontSize: 9, color: C.textLight, fontFace: "Calibri", margin: 0
    });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 3 — Built-in Sequences
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Built-in Sequences", "list · tuple · str");

  // list
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.3, y: 1.15, w: 3.0, h: 4.15,
    fill: { color: C.white }, line: { color: C.lightGray, pt: 1 }, shadow: makeShadow()
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.3, y: 1.15, w: 3.0, h: 0.35,
    fill: { color: C.blue }, line: { color: C.blue }
  });
  s.addText("list", { x: 0.44, y: 1.17, w: 2.7, h: 0.3, fontSize: 13, bold: true, color: C.white, fontFace: "Calibri", margin: 0 });
  s.addText("Ordered · Mutable · Duplicates OK", { x: 0.44, y: 1.55, w: 2.7, h: 0.28, fontSize: 8.5, color: C.textLight, fontFace: "Calibri", margin: 0, italic: true });
  codeBox(s, 0.38, 1.88, 2.84, 1.52, [
    "nums = [3, 1, 4, 1, 5]",
    "nums.append(9)",
    "nums.pop(0)       # rm first",
    "nums.sort()       # in-place",
    "nums[1:3]         # slicing",
    "stack.append(x); stack.pop()",
  ]);
  s.addText([
    { text: "Key Methods", options: { bold: true, breakLine: true, fontSize: 9, color: C.blue } },
    { text: "append  ·  pop  ·  insert\nremove  ·  sort  ·  reverse\nindex  ·  count  ·  extend\nclear  ·  copy  ·  len()", options: { fontSize: 8.5, color: C.textMid, fontFace: "Courier New" } }
  ], { x: 0.44, y: 3.46, w: 2.7, h: 1.7, valign: "top", fontFace: "Calibri" });

  // tuple
  s.addShape(pres.shapes.RECTANGLE, {
    x: 3.5, y: 1.15, w: 3.0, h: 4.15,
    fill: { color: C.white }, line: { color: C.lightGray, pt: 1 }, shadow: makeShadow()
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: 3.5, y: 1.15, w: 3.0, h: 0.35,
    fill: { color: C.purple }, line: { color: C.purple }
  });
  s.addText("tuple", { x: 3.64, y: 1.17, w: 2.7, h: 0.3, fontSize: 13, bold: true, color: C.white, fontFace: "Calibri", margin: 0 });
  s.addText("Ordered · Immutable · Hashable", { x: 3.64, y: 1.55, w: 2.7, h: 0.28, fontSize: 8.5, color: C.textLight, fontFace: "Calibri", margin: 0, italic: true });
  codeBox(s, 3.58, 1.88, 2.84, 1.52, [
    "point = (10, 20)",
    "x, y = point      # unpack",
    "d = {point: 'A'}  # dict key",
    "point[0]          # 10",
    "t = (1,)          # 1-elem",
    "point.count(10)   # 1",
  ]);
  s.addText([
    { text: "Key Methods", options: { bold: true, breakLine: true, fontSize: 9, color: C.purple } },
    { text: "index  ·  count\n(read-only — no mutation)\nHashable → valid dict key\nZero overhead vs list", options: { fontSize: 8.5, color: C.textMid, fontFace: "Courier New" } }
  ], { x: 3.64, y: 3.46, w: 2.7, h: 1.7, valign: "top", fontFace: "Calibri" });

  // str
  s.addShape(pres.shapes.RECTANGLE, {
    x: 6.7, y: 1.15, w: 3.0, h: 4.15,
    fill: { color: C.white }, line: { color: C.lightGray, pt: 1 }, shadow: makeShadow()
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: 6.7, y: 1.15, w: 3.0, h: 0.35,
    fill: { color: C.teal }, line: { color: C.teal }
  });
  s.addText("str", { x: 6.84, y: 1.17, w: 2.7, h: 0.3, fontSize: 13, bold: true, color: C.white, fontFace: "Calibri", margin: 0 });
  s.addText("Ordered · Immutable · Unicode", { x: 6.84, y: 1.55, w: 2.7, h: 0.28, fontSize: 8.5, color: C.textLight, fontFace: "Calibri", margin: 0, italic: true });
  codeBox(s, 6.78, 1.88, 2.84, 1.52, [
    's = "hello world"',
    "s.split()          # list",
    "s.upper()",
    "s.replace('o','0')",
    '",".join(["a","b"])',
    'f"SNR={10:.2f} dB"',
  ]);
  s.addText([
    { text: "Key Methods", options: { bold: true, breakLine: true, fontSize: 9, color: C.teal } },
    { text: "split  ·  join  ·  replace\nupper  ·  lower  ·  strip\nfind  ·  startswith\nformat  ·  encode  ·  len()", options: { fontSize: 8.5, color: C.textMid, fontFace: "Courier New" } }
  ], { x: 6.84, y: 3.46, w: 2.7, h: 1.7, valign: "top", fontFace: "Calibri" });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 4 — Mappings & Sets
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Mappings & Sets", "dict · set · frozenset");

  const panels = [
    {
      title: "dict", x: 0.3, color: C.green, bg: "166534",
      props: "Ordered* · Mutable · Keys unique",
      code: [
        'mods = {"BPSK":1, "QPSK":2}',
        'mods["8PSK"] = 3     # insert',
        'mods.get("OOK", 0)   # safe get',
        'del mods["QPSK"]',
        'for k,v in mods.items(): ...',
      ],
      methods: "get  ·  keys  ·  values  ·  items\nupdate  ·  pop  ·  setdefault\ndel  ·  in  ·  len()\n*insertion order (3.7+)",
    },
    {
      title: "set", x: 3.5, color: C.amber, bg: "92400E",
      props: "Unordered · Mutable · No dupes",
      code: [
        "a = {1,2,3,4}; b={3,4,5}",
        "a | b  # union",
        "a & b  # intersect -> {3,4}",
        "a - b  # difference -> {1,2}",
        "3 in a # True  O(1)",
      ],
      methods: "add  ·  remove  ·  discard  ·  pop\nunion  ·  intersection  ·  difference\nupdate  ·  issubset\nisdisjoint  ·  len()",
    },
    {
      title: "frozenset", x: 6.7, color: C.red, bg: "991B1B",
      props: "Unordered · Immutable · Hashable",
      code: [
        "fs = frozenset([1,2,3])",
        "fs2 = frozenset([3,4])",
        "fs & fs2  # frozenset({3})",
        "d = {fs: 'cfg'}  # dict key",
        "# no add/remove methods",
      ],
      methods: "union  ·  intersection\ndifference  ·  issubset\n(no mutation ops)\nHashable → dict/set element",
    },
  ];

  panels.forEach(({ title, x, color, bg, props, code, methods }) => {
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.15, w: 3.0, h: 4.15, fill: { color: C.white }, line: { color: C.lightGray, pt: 1 }, shadow: makeShadow() });
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.15, w: 3.0, h: 0.35, fill: { color: bg }, line: { color: bg } });
    s.addText(title, { x: x + 0.14, y: 1.17, w: 2.7, h: 0.3, fontSize: 13, bold: true, color: C.white, fontFace: "Calibri", margin: 0 });
    s.addText(props, { x: x + 0.14, y: 1.55, w: 2.7, h: 0.28, fontSize: 8.5, color: C.textLight, fontFace: "Calibri", margin: 0, italic: true });
    codeBox(s, x + 0.08, 1.88, 2.84, 1.42, code);
    s.addText([
      { text: "Key Methods", options: { bold: true, breakLine: true, fontSize: 9, color } },
      { text: methods, options: { fontSize: 8.5, color: C.textMid, fontFace: "Courier New" } }
    ], { x: x + 0.14, y: 3.36, w: 2.7, h: 1.85, valign: "top", fontFace: "Calibri" });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 5 — collections Module
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "collections Module", "deque · defaultdict · Counter · OrderedDict · namedtuple");

  const cols = [
    {
      title: "deque", col: "1565C0", props: "O(1) both-end ops",
      code: ["from collections import deque", "q = deque([1,2,3])", "q.appendleft(0)  # O(1)", "q.popleft()      # O(1)", "w = deque(maxlen=3) # window"],
      methods: "append · appendleft\npop · popleft\nrotate · extend\nmaxlen (auto-evict)",
    },
    {
      title: "defaultdict", col: "166534", props: "Auto-init on missing key",
      code: ["from collections import defaultdict", "d = defaultdict(list)", 'for i,lbl in enumerate(L):', '    d[lbl].append(i)', "c = defaultdict(int)"],
      methods: "(all dict methods)\nfactory called on\nmissing key access\nElim. KeyError boilerplate",
    },
    {
      title: "Counter", col: "7C3AED", props: "Count hashable objects",
      code: ["from collections import Counter", 'c = Counter(["a","b","a"])', "c.most_common(2)", "c['z']   # 0, no KeyError", "c + Counter({'a':1})"],
      methods: "most_common(n)\nelements · subtract\n+  -  &  |  ops\nupdate · fromkeys",
    },
    {
      title: "OrderedDict", col: "B45309", props: "Explicit insertion order",
      code: ["from collections import OrderedDict", "od = OrderedDict()", "od['a'] = 1; od['b'] = 2", "od.move_to_end('a')", "od.popitem(last=False)"],
      methods: "move_to_end(key, last=)\npopitem(last=True)\n(all dict methods)\nLRU cache pattern",
    },
    {
      title: "namedtuple", col: "0F766E", props: "Immutable named fields",
      code: ["from collections import namedtuple", "Sig = namedtuple('Sig',['mod','snr'])", "s = Sig('QPSK', 10.5)", "s.mod; s[0]  # both work", "s._replace(snr=15.0)"],
      methods: "_replace · _asdict\n_fields · _make\nHashable (immutable)\nZero overhead vs tuple",
    },
  ];

  cols.forEach(({ title, col, props, code, methods }, i) => {
    const x = 0.22 + i * 1.92;
    const w = 1.78;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.15, w, h: 4.2, fill: { color: C.white }, line: { color: C.lightGray, pt: 1 }, shadow: makeShadow() });
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.15, w, h: 0.32, fill: { color: col }, line: { color: col } });
    s.addText(title, { x: x + 0.08, y: 1.17, w: w - 0.16, h: 0.28, fontSize: 10, bold: true, color: C.white, fontFace: "Calibri", margin: 0 });
    s.addText(props, { x: x + 0.08, y: 1.5, w: w - 0.16, h: 0.28, fontSize: 7.5, color: C.textLight, fontFace: "Calibri", margin: 0, italic: true });
    // code block
    s.addShape(pres.shapes.RECTANGLE, { x: x + 0.06, y: 1.82, w: w - 0.12, h: 1.58, fill: { color: "F1F5F9" }, line: { color: "CBD5E1", pt: 1 } });
    const codeRows = code.map((l, ci) => ({ text: l, options: { breakLine: ci < code.length - 1, fontSize: 6.5, color: C.textDark, fontFace: "Courier New" } }));
    s.addText(codeRows, { x: x + 0.1, y: 1.88, w: w - 0.2, h: 1.48, valign: "top", margin: 0 });
    // methods
    s.addText([
      { text: "Methods", options: { bold: true, fontSize: 8, color: col, breakLine: true } },
      { text: methods, options: { fontSize: 7, color: C.textMid, fontFace: "Courier New" } }
    ], { x: x + 0.08, y: 3.46, w: w - 0.16, h: 1.75, valign: "top", fontFace: "Calibri" });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 6 — Specialized Structures
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Specialized Structures", "heapq · dataclass · array · bytearray");

  const items = [
    {
      title: "heapq", col: "1565C0", bg: "DBEAFE",
      props: "Min-heap · O(log n) push/pop · Priority queues",
      code: ["import heapq", "h = [5,1,3]; heapq.heapify(h)", "heapq.heappush(h, 0)", "heapq.heappop(h)     # min", "heapq.nlargest(3, data)"],
      methods: "heapify  ·  heappush  ·  heappop\nnlargest  ·  nsmallest\nheappushpop  ·  heapreplace\nUse (priority, item) tuples",
    },
    {
      title: "dataclass", col: "166534", bg: "DCFCE7",
      props: "Auto __init__ · __repr__ · __eq__ · Optional frozen",
      code: ["from dataclasses import dataclass, field", "@dataclass", "class Experiment:", "    name: str", "    acc: float", "    tags: list = field(default_factory=list)"],
      methods: "fields()  ·  asdict()  ·  astuple()\nreplace()  (from dataclasses)\n@dataclass(frozen=True)\n  → immutable + hashable",
    },
    {
      title: "array", col: "7C3AED", bg: "F3E8FF",
      props: "Typed numeric · Memory-efficient · Contiguous",
      code: ["from array import array", "# 'b'=int8 'i'=int32 'f'=float32 'd'=float64", "a = array('f', [1.1, 2.2, 3.3])", "a.append(4.4)", "a.frombytes(raw_bytes)"],
      methods: "append  ·  extend  ·  insert\nremove  ·  pop  ·  reverse\nfrombytes  ·  tobytes\nbuffer_info  ·  itemsize",
    },
    {
      title: "bytearray", col: "B45309", bg: "FEF3C7",
      props: "Mutable bytes · 0-255 values · Binary buffers",
      code: ['data = bytearray(b"\\x00\\x01\\x02")', "data[0] = 0xFF     # mutable", "data.append(0x04)", "bytes(data)        # immutable", "data.hex()         # '00010204'"],
      methods: "append  ·  extend  ·  insert\npop  ·  remove  ·  reverse\ndecode  ·  hex  ·  replace\nfromhex  ·  count  ·  find",
    },
  ];

  items.forEach(({ title, col, bg, props, code, methods }, i) => {
    const x = i < 2 ? 0.3 : 5.15;
    const y = i % 2 === 0 ? 1.15 : 3.42;
    const w = 4.45;
    const h = 2.0;

    s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.white }, line: { color: C.lightGray, pt: 1 }, shadow: makeShadow() });
    s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.3, fill: { color: col }, line: { color: col } });
    s.addText(title, { x: x + 0.12, y: y + 0.03, w: 2.0, h: 0.25, fontSize: 11, bold: true, color: C.white, fontFace: "Calibri", margin: 0 });
    s.addText(props, { x: x + 0.12, y: y + 0.33, w: w - 0.24, h: 0.22, fontSize: 8, color: C.textLight, fontFace: "Calibri", margin: 0, italic: true });
    // code
    s.addShape(pres.shapes.RECTANGLE, { x: x + 0.12, y: y + 0.58, w: 2.05, h: 1.28, fill: { color: "F1F5F9" }, line: { color: "CBD5E1", pt: 1 } });
    const codeRows = code.map((l, ci) => ({ text: l, options: { breakLine: ci < code.length - 1, fontSize: 7, color: C.textDark, fontFace: "Courier New" } }));
    s.addText(codeRows, { x: x + 0.17, y: y + 0.64, w: 1.95, h: 1.16, valign: "top", margin: 0 });
    // methods
    s.addText([
      { text: "Key Methods", options: { bold: true, fontSize: 8.5, color: col, breakLine: true } },
      { text: methods, options: { fontSize: 7.8, color: C.textMid, fontFace: "Courier New" } }
    ], { x: x + 2.25, y: y + 0.58, w: w - 2.37, h: 1.28, valign: "top", fontFace: "Calibri" });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 7 — Comparison Table
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Comparison Table", "All 15 structures at a glance");

  const H = { fill: { color: C.navy }, color: C.white, bold: true, fontSize: 7.5, fontFace: "Calibri", align: "center" };
  const mk = (t, opts = {}) => ({ text: t, options: { fontSize: 7, fontFace: "Calibri", color: C.textDark, valign: "middle", ...opts } });
  const yes = (t) => ({ text: t || "Yes", options: { fontSize: 7, fontFace: "Calibri", color: "166534", bold: true, align: "center", valign: "middle" } });
  const no  = (t) => ({ text: t || "No",  options: { fontSize: 7, fontFace: "Calibri", color: "991B1B", bold: false, align: "center", valign: "middle" } });
  const nm  = (t) => ({ text: t, options: { fontSize: 6.5, fontFace: "Courier New", color: C.textDark, valign: "middle" } });
  const str = (t) => ({ text: t, options: { fontSize: 7, fontFace: "Courier New", color: C.blue, bold: true, valign: "middle" } });

  const rows = [
    [str("list"),        yes(), yes(),      yes(),   mk("int"),    no(),         nm("append · pop · insert\nremove · sort · extend"),    mk("Sequences, stacks")],
    [str("tuple"),       yes(), no("No"),   yes(),   mk("int"),    no(),         nm("index · count\n(read-only)"),                       mk("Immutable records")],
    [str("str"),         yes(), no("No"),   yes(),   mk("int"),    no(),         nm("split · join · replace\nupper · find · format"),    mk("Text processing")],
    [str("dict"),        yes("Yes*"), yes(), no("Keys"), mk("key"), yes(),       nm("get · keys · values\nupdate · pop · setdefault"),   mk("Key-value lookups")],
    [str("set"),         no(),  yes(),      no(),    no(),         no(),         nm("add · remove · discard\nunion · intersection"),     mk("Uniqueness, set math")],
    [str("frozenset"),   no(),  no("No"),   no(),    no(),         no(),         nm("union · intersection\ndifference (read-only)"),     mk("Hashable sets")],
    [str("deque"),       yes(), yes(),      yes(),   mk("int"),    no(),         nm("append · appendleft\npop · popleft · rotate"),      mk("O(1) double-ended")],
    [str("heapq"),       mk("Part"), yes(), yes(),   mk("int"),    no(),         nm("heappush · heappop\nheapify · nlargest"),           mk("Priority queues")],
    [str("defaultdict"), yes("Yes*"), yes(), no("Keys"), mk("key"), yes(),       nm("(all dict methods)\nfactory on missing key"),       mk("Auto-init values")],
    [str("Counter"),     yes("Yes*"), yes(), no("Keys"), mk("key"), yes(),       nm("most_common · elements\nsubtract · +  -  ops"),     mk("Frequency counts")],
    [str("OrderedDict"), yes(), yes(),      no("Keys"), mk("key"), yes(),        nm("move_to_end\npopitem(last=)"),                      mk("Order-sensitive")],
    [str("namedtuple"),  yes(), no("No"),   yes(),   mk("int/name"), no(),       nm("_replace · _asdict\n_fields · _make"),              mk("Lightweight records")],
    [str("dataclass"),   yes(), yes("Yes+"), yes(),  no(),         no(),         nm("fields · asdict\nastuple · replace"),               mk("Structured objects")],
    [str("array"),       yes(), yes(),      yes(),   mk("int"),    no(),         nm("append · extend · insert\nfrombytes · tobytes"),    mk("Typed numeric arrays")],
    [str("bytearray"),   yes(), yes(),      yes(),   mk("int"),    no(),         nm("append · extend · pop\ndecode · hex · replace"),    mk("Mutable binary data")],
  ];

  const tableData = [
    [
      { text: "Structure", options: H },
      { text: "Ordered", options: H },
      { text: "Mutable", options: H },
      { text: "Dupes", options: H },
      { text: "Index", options: H },
      { text: "K-V", options: H },
      { text: "Key Methods", options: H },
      { text: "Best For", options: H },
    ],
    ...rows
  ];

  s.addTable(tableData, {
    x: 0.25, y: 1.12, w: 9.5,
    colW: [0.85, 0.62, 0.62, 0.55, 0.52, 0.42, 2.65, 1.95],
    border: { pt: 0.5, color: "CBD5E1" },
    rowH: 0.27,
    fill: { color: C.white },
  });

  s.addText("* Preserves insertion order (Python 3.7+)    + frozen=True makes dataclass immutable", {
    x: 0.25, y: 5.32, w: 9.5, h: 0.22,
    fontSize: 7, color: C.textLight, fontFace: "Calibri", italic: true, margin: 0
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 8 — Decision Guide
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Quick Decision Guide", "How to pick the right structure");

  const rules = [
    { q: "Need ordered sequence with duplicates?",       a: "list  or  deque (O(1) both ends)",     qc: C.blue,   ac: "DBEAFE" },
    { q: "Need immutable sequence or dict key?",         a: "tuple  or  frozenset",                 qc: C.purple, ac: "F3E8FF" },
    { q: "Need unique elements / set algebra?",          a: "set (mutable)  |  frozenset (hashable)", qc: C.teal, ac: "CCFBF1" },
    { q: "Need key → value lookup?",                     a: "dict  |  defaultdict  |  Counter  |  OrderedDict", qc: C.green, ac: "DCFCE7" },
    { q: "Need structured record (like a C struct)?",    a: "namedtuple (immutable)  |  dataclass (mutable)", qc: C.amber, ac: "FEF3C7" },
    { q: "Need min/max efficiently or a priority queue?",a: "heapq  (min-heap over a plain list)",   qc: C.red,   ac: "FEE2E2" },
    { q: "Need typed numeric array (not NumPy)?",        a: "array  or  bytearray (binary data)",   qc: "7C3AED", ac: "F3E8FF" },
  ];

  rules.forEach(({ q, a, qc, ac }, i) => {
    const y = 1.2 + i * 0.6;
    // question pill
    s.addShape(pres.shapes.RECTANGLE, { x: 0.3, y, w: 5.55, h: 0.46, fill: { color: ac }, line: { color: qc, pt: 1 } });
    s.addText(`${i + 1}.  ${q}`, { x: 0.42, y: y + 0.04, w: 5.35, h: 0.36, fontSize: 9, color: qc, bold: true, fontFace: "Calibri", margin: 0 });
    // arrow
    s.addShape(pres.shapes.RECTANGLE, { x: 5.88, y: y + 0.2, w: 0.28, h: 0.06, fill: { color: qc }, line: { color: qc } });
    s.addText("→", { x: 5.9, y: y + 0.1, w: 0.28, h: 0.28, fontSize: 12, color: qc, align: "center", margin: 0 });
    // answer pill
    s.addShape(pres.shapes.RECTANGLE, { x: 6.2, y, w: 3.5, h: 0.46, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(a, { x: 6.32, y: y + 0.07, w: 3.28, h: 0.34, fontSize: 8.5, color: C.white, fontFace: "Courier New", margin: 0 });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 9 — Summary / Thank You
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.navy };

  // Right decorative panel (same as title)
  s.addShape(pres.shapes.RECTANGLE, { x: 6.8, y: 0, w: 3.2, h: 5.625, fill: { color: "0A1628" }, line: { color: "0A1628" } });
  s.addShape(pres.shapes.RECTANGLE, { x: 6.8, y: 0, w: 0.06, h: 5.625, fill: { color: C.skyBlue }, line: { color: C.skyBlue } });

  s.addText("Key Takeaways", { x: 0.6, y: 0.5, w: 6.0, h: 0.6, fontSize: 28, bold: true, color: C.white, fontFace: "Calibri", margin: 0 });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 1.18, w: 2.5, h: 0.05, fill: { color: C.skyBlue }, line: { color: C.skyBlue } });

  const points = [
    ["list / deque",      "Sequences — deque wins when you need O(1) both ends"],
    ["dict / Counter",    "Mappings — Counter for tallying, defaultdict to skip KeyError"],
    ["set / frozenset",   "Set math in O(1) — frozenset when you need a hashable set"],
    ["namedtuple",        "Zero-cost named fields; hashable like a tuple"],
    ["dataclass",         "Replaces boilerplate __init__/__repr__; frozen=True for immutability"],
    ["heapq",             "Min-heap — O(log n) push/pop; use for priority queues & top-N"],
  ];

  points.forEach(([name, desc], i) => {
    s.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 1.38 + i * 0.65, w: 6.0, h: 0.52, fill: { color: "0A2040" }, line: { color: "1E3A5C", pt: 1 } });
    s.addText(name, { x: 0.74, y: 1.42 + i * 0.65, w: 1.25, h: 0.4, fontSize: 9, bold: true, color: C.skyBlue, fontFace: "Courier New", margin: 0 });
    s.addText(desc, { x: 2.1, y: 1.44 + i * 0.65, w: 4.35, h: 0.38, fontSize: 9, color: "CADCFC", fontFace: "Calibri", margin: 0 });
  });

  // Right panel summary
  const cats = ["Sequences", "Mappings", "Sets", "Records", "Priority", "Binary"];
  const clrs = ["3B82F6", "22C55E", "A855F7", "F59E0B", "EF4444", "14B8A6"];
  cats.forEach((c, i) => {
    s.addShape(pres.shapes.RECTANGLE, { x: 7.1, y: 0.45 + i * 0.84, w: 2.5, h: 0.65, fill: { color: "0A2040" }, line: { color: clrs[i], pt: 1.5 } });
    s.addText(c, { x: 7.2, y: 0.58 + i * 0.84, w: 2.3, h: 0.38, fontSize: 11, bold: true, color: clrs[i], fontFace: "Calibri", align: "center", margin: 0 });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
pres.writeFile({ fileName: path.join(__dirname, "Python_Data_Structures_Playbook.pptx") })
  .then(() => console.log("PPTX saved → Python_Data_Structures_Playbook.pptx"))
  .catch(err => { console.error(err); process.exit(1); });
