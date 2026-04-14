const pptxgen = require("pptxgenjs");
const path = require("path");

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "NumPy & Pandas Playbook";

// ── Palette ───────────────────────────────────────────────────────────────────
const C = {
  ocean:    "065A82",  // dominant dark blue
  teal:     "0E7490",
  npBlue:   "1565C0",  // NumPy blue
  pdPurple: "6A0DAD",  // Pandas purple
  pdPink:   "B5006A",
  ice:      "E0F2FE",
  lavender: "EDE9FE",
  offWhite: "F5F8FC",
  white:    "FFFFFF",
  lightGray:"E8EEF8",
  textDark: "0D1B2E",
  textMid:  "334155",
  textLight:"64748B",
  green:    "166534",
  greenBg:  "DCFCE7",
  amber:    "92400E",
  amberBg:  "FEF3C7",
  slate:    "1E293B",
  skyBlue:  "38BDF8",
};

const makeShadow = () => ({ type: "outer", blur: 7, offset: 3, angle: 135, color: "000000", opacity: 0.10 });

// ── Helpers ───────────────────────────────────────────────────────────────────
function titleBar(slide, text, subtitle, color) {
  const col = color || C.ocean;
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 10, h: 1.05, fill: { color: col }, line: { color: col }
  });
  slide.addText(text, {
    x: 0.45, y: 0.08, w: 9.1, h: 0.68,
    fontSize: 22, bold: true, color: C.white, fontFace: "Calibri", margin: 0
  });
  if (subtitle) {
    slide.addText(subtitle, {
      x: 0.45, y: 0.74, w: 9.1, h: 0.26,
      fontSize: 10.5, color: "B0D4F0", fontFace: "Calibri", margin: 0
    });
  }
}

function card(slide, x, y, w, h, title, headerColor, items, codeItems) {
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h, fill: { color: C.white }, line: { color: C.lightGray, pt: 1 }, shadow: makeShadow()
  });
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h: 0.3, fill: { color: headerColor }, line: { color: headerColor }
  });
  slide.addText(title, {
    x: x + 0.1, y: y + 0.03, w: w - 0.2, h: 0.24,
    fontSize: 10, bold: true, color: C.white, fontFace: "Calibri", margin: 0
  });
  if (items && items.length) {
    const rows = items.map((it, i) => ({
      text: it,
      options: { bullet: true, breakLine: i < items.length - 1, fontSize: 8, color: C.textMid, fontFace: "Calibri" }
    }));
    slide.addText(rows, { x: x + 0.1, y: y + 0.36, w: w - 0.2, h: h - 0.46, valign: "top" });
  }
  if (codeItems && codeItems.length) {
    slide.addShape(pres.shapes.RECTANGLE, {
      x: x + 0.08, y: y + 0.34, w: w - 0.16, h: h - 0.44,
      fill: { color: "F0F4F8" }, line: { color: "C8D8E8", pt: 1 }
    });
    const rows = codeItems.map((l, i) => ({
      text: l, options: { breakLine: i < codeItems.length - 1, fontSize: 7.2, color: C.textDark, fontFace: "Courier New" }
    }));
    slide.addText(rows, { x: x + 0.12, y: y + 0.38, w: w - 0.24, h: h - 0.52, valign: "top", margin: 0 });
  }
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 1 — Title
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.ocean };

  // Right decorative panel
  s.addShape(pres.shapes.RECTANGLE, { x: 6.9, y: 0, w: 3.1, h: 5.625, fill: { color: "041E30" }, line: { color: "041E30" } });
  s.addShape(pres.shapes.RECTANGLE, { x: 6.9, y: 0, w: 0.06, h: 5.625, fill: { color: C.skyBlue }, line: { color: C.skyBlue } });

  // Titles
  s.addText("NumPy", {
    x: 0.6, y: 0.85, w: 6.1, h: 0.9,
    fontSize: 52, bold: true, color: C.skyBlue, fontFace: "Calibri", margin: 0
  });
  s.addText("& Pandas", {
    x: 0.6, y: 1.72, w: 6.1, h: 0.9,
    fontSize: 52, bold: true, color: C.white, fontFace: "Calibri", margin: 0
  });
  s.addText("Reference Playbook", {
    x: 0.6, y: 2.65, w: 6.1, h: 0.55,
    fontSize: 26, color: "B0D4F0", fontFace: "Calibri", margin: 0
  });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 3.32, w: 3.0, h: 0.05, fill: { color: C.skyBlue }, line: { color: C.skyBlue } });
  s.addText("Arrays · DataFrames · Linear Algebra · GroupBy · Merge", {
    x: 0.6, y: 3.5, w: 6.1, h: 0.35,
    fontSize: 11, color: "7EB8F7", fontFace: "Calibri", margin: 0
  });

  // Right panel topic badges
  const badges = [
    ["Array Creation", C.npBlue],   ["Indexing & Slicing", C.npBlue],
    ["Math & LinAlg",  C.npBlue],   ["DataFrame Basics",   C.pdPurple],
    ["Select & Filter",C.pdPurple], ["GroupBy & Merge",    C.pdPurple],
  ];
  badges.forEach(([label, col], i) => {
    s.addShape(pres.shapes.RECTANGLE, {
      x: 7.1, y: 0.38 + i * 0.86, w: 2.6, h: 0.62,
      fill: { color: "041E30" }, line: { color: col, pt: 1.5 }
    });
    s.addText(label, {
      x: 7.15, y: 0.52 + i * 0.86, w: 2.5, h: 0.34,
      fontSize: 10, bold: true, color: col, fontFace: "Calibri", align: "center", margin: 0
    });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 2 — Agenda
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Agenda", "Two libraries — one playbook");

  const sections = [
    ["01", "Array Creation & Properties",     "zeros · ones · arange · linspace · random · shape · dtype",        C.npBlue,   "DBEAFE"],
    ["02", "Indexing, Slicing & Broadcasting","Boolean masks · fancy index · np.where · broadcasting rules",       C.npBlue,   "DBEAFE"],
    ["03", "Math, LinAlg & Manipulation",     "sum/mean/std · @ matmul · linalg · reshape · stack · split",        C.npBlue,   "DBEAFE"],
    ["04", "DataFrame Basics & IO",           "pd.DataFrame · Series · read_csv · to_csv · head · describe",       C.pdPurple, "EDE9FE"],
    ["05", "Selection & Filtering",           "loc · iloc · query · boolean mask · at/iat",                        C.pdPurple, "EDE9FE"],
    ["06", "Cleaning, GroupBy & Merging",     "dropna · fillna · astype · groupby · agg · merge · concat · pivot", C.pdPurple, "EDE9FE"],
  ];

  sections.forEach(([num, title, sub, col, bg], i) => {
    const x = i < 3 ? 0.35 : 5.15;
    const y = 1.22 + (i % 3) * 1.34;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: 4.55, h: 1.16, fill: { color: C.white }, line: { color: col, pt: 1.5 }, shadow: makeShadow() });
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: 0.54, h: 1.16, fill: { color: bg }, line: { color: bg } });
    s.addText(num, { x: x + 0.04, y: y + 0.3, w: 0.46, h: 0.56, fontSize: 18, bold: true, color: col, fontFace: "Calibri", align: "center", margin: 0 });
    s.addText(title, { x: x + 0.65, y: y + 0.1, w: 3.78, h: 0.38, fontSize: 11.5, bold: true, color: C.textDark, fontFace: "Calibri", margin: 0 });
    s.addText(sub,   { x: x + 0.65, y: y + 0.52, w: 3.78, h: 0.5,  fontSize: 8.2,  color: C.textLight, fontFace: "Calibri", margin: 0 });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 3 — NumPy: Array Creation & Properties
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "NumPy — Array Creation & Properties", "Build arrays from lists, ranges, random distributions, or initializers", C.npBlue);

  // 6 cards, 2 rows of 3
  const cards = [
    { title: "From Lists",         code: ["np.array([1,2,3])           # 1-D", "np.array([[1,2],[3,4]])   # 2-D (2,2)", "np.array([1,2], dtype=np.complex64)"] },
    { title: "Zeros, Ones, Eye",   code: ["np.zeros((3, 4))            # float64", "np.ones((2,3), dtype=int)", "np.eye(4)                 # identity", "np.full((2,2), 7)         # constant"] },
    { title: "Ranges & Linspace",  code: ["np.arange(0, 10, 2)        # [0,2,4,6,8]", "np.arange(0, 1, 0.1)      # 10 floats", "np.linspace(0, 2*pi, 100) # 100 pts"] },
    { title: "Random",             code: ["rng = np.random.default_rng(42)", "rng.standard_normal((3,4)) # N(0,1)", "rng.integers(0, 10, (3,3))# uniform int", "rng.uniform(0, 1, 100)    # U[0,1]"] },
    { title: "Array Properties",   code: ["a.shape    # (rows, cols, ...)", "a.dtype    # float64 / complex128", "a.ndim     # number of axes", "a.size     # total elements", "a.itemsize # bytes per element"] },
    { title: "Type Casting & Copy",code: ["a.astype(np.float32)        # cast", "a.copy()                   # deep copy", "a.view(np.float32)         # reinterpret", "np.frombuffer(buf, np.float32)"] },
  ];

  cards.forEach(({ title, code }, i) => {
    const x = 0.28 + (i % 3) * 3.18;
    const y = i < 3 ? 1.15 : 3.35;
    card(s, x, y, 3.04, 2.0, title, C.npBlue, null, code);
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 4 — NumPy: Indexing, Slicing & Broadcasting
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "NumPy — Indexing, Slicing & Broadcasting", "Zero-copy views, boolean masks, and shape-compatible automatic expansion", C.npBlue);

  // Left column: 3 stacked cards
  const left = [
    { title: "Basic Indexing & Slicing", code: ["a = np.arange(12).reshape(3,4)", "a[1, 2]         # element (row1, col2)", "a[:, 2]         # column 2 as 1-D", "a[0:2, 1:3]     # 2x2 submatrix (VIEW)", "a[..., -1]      # last col (any ndim)"] },
    { title: "Boolean Masks", code: ["a[a > 5]        # 1-D array of matching elems", "a[a % 2 == 0] = 0               # in-place", "mask = (a > 2) & (a < 8)        # combine", "rows = np.where(a.sum(1) > 10)  # row idx"] },
    { title: "Fancy Indexing", code: ["a[[0, 2], :]    # rows 0 and 2", "a[:, [1, 3]]    # columns 1 and 3", "idx = np.argsort(a[:, 0])       # sort idx", "a[idx]          # rows sorted by col-0"] },
  ];

  left.forEach(({ title, code }, i) => {
    card(s, 0.28, 1.15 + i * 1.48, 4.55, 1.32, title, C.npBlue, null, code);
  });

  // Right column: broadcasting explanation + np.where
  s.addShape(pres.shapes.RECTANGLE, {
    x: 5.05, y: 1.15, w: 4.67, h: 2.2,
    fill: { color: C.white }, line: { color: C.lightGray, pt: 1 }, shadow: makeShadow()
  });
  s.addShape(pres.shapes.RECTANGLE, { x: 5.05, y: 1.15, w: 4.67, h: 0.3, fill: { color: C.teal }, line: { color: C.teal } });
  s.addText("Broadcasting Rules", { x: 5.18, y: 1.17, w: 4.4, h: 0.24, fontSize: 10, bold: true, color: C.white, fontFace: "Calibri", margin: 0 });

  const bRules = [
    ["Shapes are compared right-to-left", ""],
    ["Dims equal OR one of them is 1 → OK", ""],
    ["Size-1 dim stretches to match partner", ""],
    ["(4,3) + (3,) → (3,) treated as (1,3)", ""],
    ["(4,3) + (4,1) → both expand to (4,3)", ""],
  ];
  const bRows = [
    { text: "Rule 1:  Shapes compared right → left", options: { bullet: true, breakLine: true, fontSize: 8.5, color: C.textMid, fontFace: "Calibri" } },
    { text: "Rule 2:  Dims match if equal or one is 1", options: { bullet: true, breakLine: true, fontSize: 8.5, color: C.textMid, fontFace: "Calibri" } },
    { text: "Rule 3:  Size-1 dim expands to match", options: { bullet: true, breakLine: true, fontSize: 8.5, color: C.textMid, fontFace: "Calibri" } },
  ];
  s.addText(bRows, { x: 5.18, y: 1.5, w: 4.4, h: 0.55, valign: "top", fontFace: "Calibri" });

  // Broadcasting examples code
  s.addShape(pres.shapes.RECTANGLE, { x: 5.15, y: 2.1, w: 4.49, h: 1.16, fill: { color: "F0F4F8" }, line: { color: "C8D8E8", pt: 1 } });
  const bCode = [
    "a = np.random.randn(4, 3)",
    "# Subtract column mean (shape (3,))",
    "a - a.mean(axis=0)             # (4,3)-(3,)=(4,3)",
    "# Subtract row mean (shape (4,1))",
    "a - a.mean(axis=1, keepdims=True)  # (4,3)-(4,1)",
    "# Z-score normalize",
    "z = (a - a.mean(0)) / a.std(0)",
  ];
  const bCodeRows = bCode.map((l, i) => ({ text: l, options: { breakLine: i < bCode.length - 1, fontSize: 7, color: C.textDark, fontFace: "Courier New" } }));
  s.addText(bCodeRows, { x: 5.2, y: 2.16, w: 4.38, h: 1.02, valign: "top", margin: 0 });

  // np.where card
  card(s, 5.05, 3.4, 4.67, 1.88, "np.where — Conditional Selection", C.teal, null, [
    "np.where(condition, x, y)  # element-wise if/else",
    "np.where(a > 0, a, 0)      # ReLU activation",
    "np.where(a > 0, 1, -1)     # sign function",
    "# Get indices where condition is True",
    "rows, cols = np.where(a > 5)",
    "# Use argmax/argmin for index of max/min",
    "a.argmax(axis=1)           # col idx of max per row",
  ]);
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 5 — NumPy: Math, LinAlg & Manipulation
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "NumPy — Math, Linear Algebra & Manipulation", "Aggregations · matrix ops · reshape · stack · split", C.npBlue);

  const panels = [
    { title: "Aggregations (axis-aware)", col: C.npBlue, code: [
      "a.sum()          # all elements",
      "a.sum(axis=0)    # per-column (shape (cols,))",
      "a.mean(axis=1)   # per-row",
      "a.std(axis=0, ddof=1)      # sample std",
      "a.cumsum(axis=0)           # running sum",
      "a.min(); a.max(); a.ptp()  # range",
      "np.clip(a, 0, 1)           # clamp",
    ]},
    { title: "Math & Ufuncs", col: C.teal, code: [
      "np.abs(a)        # |x|",
      "np.sqrt(a)       # sqrt  (NaN if a<0)",
      "np.exp(a)        # e^x",
      "np.log(a + 1e-8) # safe log",
      "np.sin / np.cos  # trig element-wise",
      "np.round(a, 3)   # round to 3 decimals",
      "np.conj(a)       # complex conjugate",
    ]},
    { title: "Matrix Multiply & LinAlg", col: "1B5E20", code: [
      "A @ B            # matmul  (preferred)",
      "np.dot(a, b)     # dot product / matmul",
      "np.linalg.inv(A) # inverse",
      "np.linalg.solve(A, b)      # Ax = b",
      "vals, vecs = np.linalg.eig(A)",
      "U,S,Vt = np.linalg.svd(A, full_matrices=False)",
      "np.linalg.norm(a, axis=1)  # row norms",
    ]},
    { title: "Reshape & Transpose", col: C.npBlue, code: [
      "a.reshape(4, 6)  # new shape (no copy)",
      "a.reshape(2,-1)  # -1 = infer",
      "a.T              # transpose (view)",
      "np.transpose(a, (0,2,1)) # reorder axes",
      "a.flatten()      # 1-D copy",
      "a.ravel()        # 1-D view (if possible)",
      "a[np.newaxis,:]  # insert size-1 axis",
    ]},
    { title: "Stack & Concatenate", col: C.teal, code: [
      "np.vstack([a, b])              # row-wise",
      "np.hstack([a, b])              # col-wise",
      "np.concatenate([a,b], axis=0)  # flexible axis",
      "np.stack([a, b], axis=0)       # new axis",
      "np.block([[A,B],[C,D]])        # block matrix",
    ]},
    { title: "Split", col: "1B5E20", code: [
      "np.split(a, 3, axis=0)  # 3 equal pieces",
      "np.split(a, [2,4])      # at indices 2,4",
      "np.vsplit(a, 2)         # vertical halves",
      "np.hsplit(a, 4)         # horizontal quarters",
      "# For uneven splits use array_split()",
      "np.array_split(a, 7)    # 7 approx-equal",
    ]},
  ];

  panels.forEach(({ title, col, code }, i) => {
    const x = 0.28 + (i % 3) * 3.18;
    const y = i < 3 ? 1.15 : 3.35;
    card(s, x, y, 3.04, 2.0, title, col, null, code);
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 6 — Pandas: DataFrame Basics & IO
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Pandas — DataFrame Basics & IO", "Create · load · inspect · index", C.pdPurple);

  // Left: creation cards (top 2)
  card(s, 0.28, 1.15, 4.55, 1.98, "Creating DataFrames & Series", C.pdPurple, null, [
    "import pandas as pd, numpy as np",
    "# From dict of lists",
    "df = pd.DataFrame({'mod':['BPSK','QPSK'], 'snr':[5,10], 'acc':[0.72,0.91]})",
    "# From NumPy array",
    "df = pd.DataFrame(np.random.randn(100,3), columns=['I','Q','label'])",
    "# Series",
    "s = pd.Series([10,20,30], index=['a','b','c'], name='val')",
  ]);

  card(s, 0.28, 3.26, 4.55, 2.06, "Reading & Writing", C.pdPurple, null, [
    "pd.read_csv('data.csv', index_col=0)",
    "pd.read_csv(url, parse_dates=['ts'])",
    "pd.read_excel('f.xlsx', sheet_name='Sheet1')",
    "pd.read_parquet('f.parquet')   # fast columnar",
    "pd.read_json('data.json')",
    "df.to_csv('out.csv', index=False)",
    "df.to_parquet('out.parquet', compression='snappy')",
  ]);

  // Right: inspection + index cards
  card(s, 5.05, 1.15, 4.67, 1.62, "Inspecting DataFrames", C.teal, null, [
    "df.head(10) / df.tail(5)       # preview rows",
    "df.shape   # (rows, cols)",
    "df.info()  # dtypes + null counts",
    "df.describe()                  # summary stats",
    "df.dtypes / df.columns / df.index",
    "df['col'].value_counts()       # frequency",
  ]);

  card(s, 5.05, 2.92, 4.67, 1.55, "Index Operations", C.pdPurple, null, [
    "df.set_index('id', inplace=True)   # set index",
    "df.reset_index(drop=False)         # restore",
    "df.sort_index() / df.sort_values('col')",
    "df.reindex(new_idx)               # align to new idx",
    "df.rename_axis('experiment')       # name the index",
  ]);

  card(s, 5.05, 4.6, 4.67, 0.72, "NumPy Bridge", C.teal, null, [
    "arr = df.values                # ndarray (no labels)",
    "arr = df.to_numpy(dtype=float) # explicit cast",
  ]);
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 7 — Pandas: Selection & Filtering
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Pandas — Selection & Filtering", "loc · iloc · boolean masks · query · at/iat", C.pdPurple);

  // Top row: 3 cards
  const topCards = [
    { title: "Column Selection", col: C.pdPurple, code: [
      "df['price']           # Series",
      "df[['A','B']]         # DataFrame",
      "df.filter(like='score')  # match name",
      "df.select_dtypes(include='number')",
    ]},
    { title: ".loc  — Label-based", col: C.pdPink, code: [
      "df.loc[5]             # row with label 5",
      "df.loc[0:5, 'A':'C']  # inclusive slice",
      "df.loc[mask, 'col']   # bool mask + column",
      "df.loc[df.snr>10, 'acc'].mean()",
    ]},
    { title: ".iloc — Position-based", col: C.teal, code: [
      "df.iloc[0]            # first row",
      "df.iloc[-1]           # last row",
      "df.iloc[0:5, 1:3]     # exclusive slice",
      "df.iloc[:, [0,2,4]]   # columns by position",
    ]},
  ];
  topCards.forEach(({ title, col, code }, i) => {
    card(s, 0.28 + i * 3.24, 1.15, 3.08, 1.92, title, col, null, code);
  });

  // Bottom row
  const botCards = [
    { title: "Boolean Filtering", col: C.pdPurple, w: 4.55, code: [
      "df[df['snr'] > 10]                   # simple mask",
      "df[(df.snr>5) & (df.acc>0.8)]        # AND",
      "df[df.mod.isin(['BPSK','QPSK'])]     # membership",
      "df[~df['label'].isna()]              # not-null",
      "df[df.score.between(0.5, 0.9)]       # range",
    ]},
    { title: ".query() and fast accessors", col: C.pdPink, w: 3.06, code: [
      "df.query('snr>10 and mod==\"QPSK\"')",
      "df.query('@threshold < score')  # local var",
      "# Single cell (fastest access)",
      "df.at[0, 'acc']       # label",
      "df.iat[0, 2]          # position",
    ]},
    { title: ".where() and .mask()", col: C.teal, w: 2.0, code: [
      "df.where(df>0)   # NaN where False",
      "df.mask(df<0)    # NaN where True",
      "df['x'].clip(0,1)",
    ]},
  ];

  let x = 0.28;
  botCards.forEach(({ title, col, w, code }) => {
    card(s, x, 3.2, w, 2.1, title, col, null, code);
    x += w + 0.17;
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 8 — Pandas: Cleaning, GroupBy & Merging
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "Pandas — Cleaning, GroupBy & Merging", "dropna · fillna · groupby · agg · merge · concat · pivot", C.pdPurple);

  // 2 rows × 3 cols
  const panels = [
    { title: "Handling Missing Data", col: C.pdPurple, code: [
      "df.isna().sum()            # NaN per column",
      "df.dropna()                # drop any NaN row",
      "df.dropna(subset=['acc'])  # specific col",
      "df.fillna(0)               # fill with constant",
      "df.fillna(df.mean())       # fill with mean",
      "df['x'].interpolate()      # linear interp",
    ]},
    { title: "Cleaning & Transforms", col: C.pdPink, code: [
      "df['snr'] = df['snr'].astype(float)",
      "df.rename(columns={'acc':'accuracy'})",
      "df.drop_duplicates(subset=['id'])",
      "df.replace(-1, np.nan)     # -1 -> NaN",
      "df['norm'] = (df['v']-df['v'].mean())/df['v'].std()",
      "df.apply(np.log1p)         # log(1+x) all cols",
    ]},
    { title: "GroupBy & Aggregation", col: C.teal, code: [
      "df.groupby('mod')['acc'].mean()",
      "df.groupby('mod').agg({'acc':['mean','std'],'snr':'count'})",
      "# Group-aware transform (keeps index)",
      "df['z'] = df.groupby('mod')['acc'].transform(",
      "    lambda x: (x-x.mean())/x.std())",
      "df.groupby('mod').apply(custom_func)",
    ]},
    { title: "Merge (SQL-style)", col: C.pdPurple, code: [
      "pd.merge(df1, df2, on='id', how='inner')",
      "pd.merge(df1, df2, on='id', how='left')",
      "pd.merge(df1, df2, left_on='a', right_on='b')",
      "# Indicator column",
      "pd.merge(df1, df2, on='id', how='outer', indicator=True)",
    ]},
    { title: "Concat & Join", col: C.pdPink, code: [
      "pd.concat([df1,df2], ignore_index=True)",
      "pd.concat([df1,df2], axis=1)   # side by side",
      "pd.concat([df1,df2], keys=['e1','e2'])",
      "df1.join(df2, on='key', how='left')",
      "df1.combine_first(df2)  # fill NaN from df2",
    ]},
    { title: "Pivot & Reshape", col: C.teal, code: [
      "df.pivot_table(values='acc',",
      "    index='mod', columns='snr_bin',",
      "    aggfunc='mean', fill_value=0)",
      "df.melt(id_vars=['mod'], value_vars=['acc','snr'])",
      "df.pivot(index='row', columns='col', values='val')",
    ]},
  ];

  panels.forEach(({ title, col, code }, i) => {
    const x = 0.28 + (i % 3) * 3.18;
    const y = i < 3 ? 1.15 : 3.35;
    card(s, x, y, 3.04, 2.0, title, col, null, code);
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 9 — Reference Table
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  titleBar(s, "NumPy vs Pandas — Key Methods at a Glance", "Side-by-side comparison of the most-used functions");

  const H = (t) => ({ text: t, options: { bold: true, fontSize: 7.5, fontFace: "Calibri", color: C.white, valign: "middle", align: "left" } });
  const nm = (t, col) => ({ text: t, options: { fontSize: 7, fontFace: "Courier New", color: col || C.textDark, valign: "middle" } });
  const tx = (t) => ({ text: t, options: { fontSize: 7, fontFace: "Calibri", color: C.textDark, valign: "middle" } });

  const tableData = [
    [H("Task"), H("NumPy"), H("Pandas")],
    [tx("Create"),        nm("np.array / zeros / ones / arange"), nm("pd.DataFrame() / pd.read_csv()")],
    [tx("Shape / Info"),  nm("a.shape, a.dtype, a.ndim"),         nm("df.shape, df.info(), df.dtypes")],
    [tx("Select rows"),   nm("a[1:5] / a[mask]"),                 nm("df.iloc[1:5] / df[mask]")],
    [tx("Select cols"),   nm("a[:, 2] / a[:, [0,2]]"),            nm("df['A'] / df[['A','B']] / df.iloc[:,2]")],
    [tx("Filter"),        nm("a[a > 5]  / np.where(cond,x,y)"),   nm("df[df.x>5]  / df.query('x>5')")],
    [tx("Aggregate"),     nm("a.sum(axis=0) / a.mean(axis=1)"),   nm("df.sum() / df.groupby().mean()")],
    [tx("Sort"),          nm("np.sort(a) / a.argsort()"),         nm("df.sort_values('col') / df.sort_index()")],
    [tx("Join / Stack"),  nm("np.vstack / hstack / concatenate"), nm("pd.merge() / pd.concat() / df.join()")],
    [tx("Apply func"),    nm("np.vectorize(f)(a) / ufuncs"),      nm("df.apply(f) / df['x'].map(f)")],
    [tx("Missing data"),  nm("np.nan / np.isnan(a)"),             nm("df.isna() / df.dropna() / df.fillna()")],
    [tx("Math"),          nm("np.sum/mean/std/clip/abs/log"),     nm("df.sum/mean/std/clip (col-wise)")],
    [tx("Matrix math"),   nm("a @ b / np.linalg.inv / svd"),      nm("(use .to_numpy() then NumPy)")],
    [tx("Reshape"),       nm("a.reshape / .T / np.stack"),        nm("df.pivot / df.melt / df.T")],
    [tx("String ops"),    nm("(use Python str / regex)"),         nm("df['s'].str.upper/split/contains")],
    [tx("DateTime"),      nm("(use Python datetime)"),            nm("pd.to_datetime / df.dt.year/month/hour")],
  ];

  s.addTable(tableData, {
    x: 0.25, y: 1.12, w: 9.5,
    colW: [1.1, 4.1, 4.3],
    border: { pt: 0.5, color: "C0C8D8" },
    rowH: 0.255,
    fill: { color: C.white },
    autoPage: false,
  });

  // Alternate row colors manually via shape under table is not straightforward in pptxgenjs,
  // so we rely on the table styling. Add a note.
  s.addText("NumPy = raw arrays, no labels, maximum performance    |    Pandas = labeled, heterogeneous, tabular data with IO and grouping", {
    x: 0.25, y: 5.35, w: 9.5, h: 0.2,
    fontSize: 7.2, color: C.textLight, fontFace: "Calibri", italic: true, margin: 0
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// SLIDE 10 — When to Use What + Takeaways
// ─────────────────────────────────────────────────────────────────────────────
{
  const s = pres.addSlide();
  s.background = { color: C.ocean };

  // Right panel
  s.addShape(pres.shapes.RECTANGLE, { x: 6.9, y: 0, w: 3.1, h: 5.625, fill: { color: "041E30" }, line: { color: "041E30" } });
  s.addShape(pres.shapes.RECTANGLE, { x: 6.9, y: 0, w: 0.06, h: 5.625, fill: { color: C.skyBlue }, line: { color: C.skyBlue } });

  s.addText("Key Takeaways", { x: 0.55, y: 0.35, w: 6.1, h: 0.6, fontSize: 28, bold: true, color: C.white, fontFace: "Calibri", margin: 0 });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.55, y: 1.03, w: 2.6, h: 0.05, fill: { color: C.skyBlue }, line: { color: C.skyBlue } });

  const takeaways = [
    [C.npBlue,   "NumPy ndarray",  "Raw numeric ops, matrix math, signal processing, FFT"],
    [C.pdPurple, "pandas DataFrame","Labeled tabular data, IO, groupby, merge, string/datetime"],
    [C.teal,     "a @ b  ( @ op )", "Prefer @ over np.dot for matrix multiply — cleaner & faster"],
    [C.npBlue,   "axis= param",    "axis=0 collapses rows (per-column), axis=1 collapses cols (per-row)"],
    [C.pdPurple, "loc vs iloc",    "loc = labels (inclusive), iloc = positions (exclusive end)"],
    [C.teal,     "groupby + transform", "Keeps original index — perfect for adding group-level features"],
    [C.npBlue,   "Broadcasting",   "No loops: (4,3) op (3,) auto-expands right-to-left"],
  ];

  takeaways.forEach(([col, name, desc], i) => {
    s.addShape(pres.shapes.RECTANGLE, { x: 0.55, y: 1.2 + i * 0.62, w: 6.1, h: 0.52, fill: { color: "0A2745" }, line: { color: col, pt: 1 } });
    s.addText(name, { x: 0.68, y: 1.24 + i * 0.62, w: 1.5, h: 0.38, fontSize: 8.5, bold: true, color: col, fontFace: "Courier New", margin: 0 });
    s.addText(desc, { x: 2.28, y: 1.26 + i * 0.62, w: 4.24, h: 0.35, fontSize: 8.5, color: "B0D4F0", fontFace: "Calibri", margin: 0 });
  });

  // Right panel categories
  const cats = [["NumPy", C.npBlue, ["Array", "Math", "LinAlg", "Broadcast"]], ["Pandas", C.pdPurple, ["DataFrame", "GroupBy", "Merge", "Str/DT"]]];
  cats.forEach(([lib, col, items], li) => {
    const y0 = 0.3 + li * 2.7;
    s.addText(lib, { x: 7.1, y: y0, w: 2.6, h: 0.45, fontSize: 14, bold: true, color: col, fontFace: "Calibri", align: "center", margin: 0 });
    items.forEach((item, ii) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 7.15, y: y0 + 0.5 + ii * 0.52, w: 2.5, h: 0.42, fill: { color: "041E30" }, line: { color: col, pt: 1 } });
      s.addText(item, { x: 7.15, y: y0 + 0.58 + ii * 0.52, w: 2.5, h: 0.28, fontSize: 10, color: col, fontFace: "Calibri", align: "center", margin: 0 });
    });
  });
}

// ─────────────────────────────────────────────────────────────────────────────
pres.writeFile({ fileName: path.join(__dirname, "NumPy_Pandas_Playbook.pptx") })
  .then(() => console.log("PPTX saved -> NumPy_Pandas_Playbook.pptx"))
  .catch(err => { console.error(err); process.exit(1); });
