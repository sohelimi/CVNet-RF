import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak
)
from reportlab.lib.enums import TA_CENTER

OUTPUT = str(Path(__file__).resolve().parent / "NumPy_Pandas_Playbook.pdf")

doc = SimpleDocTemplate(OUTPUT, pagesize=letter,
    leftMargin=0.75*inch, rightMargin=0.75*inch,
    topMargin=0.9*inch, bottomMargin=0.85*inch)

# ── Palette ───────────────────────────────────────────────────────────────────
NP_BLUE    = colors.HexColor("#1565c0")
PD_PURPLE  = colors.HexColor("#6a0dad")
OCEAN      = colors.HexColor("#065a82")
GREEN      = colors.HexColor("#2e7d32")
AMBER      = colors.HexColor("#c05000")
CODE_BG    = colors.HexColor("#f0f4f8")
NP_BG      = colors.HexColor("#dbeafe")
PD_BG      = colors.HexColor("#ede9fe")
TEXT       = colors.HexColor("#1a1a1a")
SUBTEXT    = colors.HexColor("#555555")
BORDER     = colors.HexColor("#c0c8d8")
WHITE      = colors.white

def S(name, **kw): return ParagraphStyle(name, **kw)

title_s   = S("T",  fontSize=28, leading=34, textColor=OCEAN,  fontName="Helvetica-Bold", spaceAfter=4, alignment=TA_CENTER)
sub_s     = S("Su", fontSize=11, leading=14, textColor=SUBTEXT, fontName="Helvetica",      spaceAfter=20, alignment=TA_CENTER)
h1_s      = S("H1", fontSize=17, leading=21, textColor=OCEAN,  fontName="Helvetica-Bold", spaceBefore=16, spaceAfter=5)
h1np_s    = S("H1NP", fontSize=17, leading=21, textColor=NP_BLUE,  fontName="Helvetica-Bold", spaceBefore=16, spaceAfter=5)
h1pd_s    = S("H1PD", fontSize=17, leading=21, textColor=PD_PURPLE, fontName="Helvetica-Bold", spaceBefore=16, spaceAfter=5)
h2_s      = S("H2", fontSize=12, leading=16, textColor=GREEN,  fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=3)
body_s    = S("B",  fontSize=9.5, leading=14, textColor=TEXT,  fontName="Helvetica", spaceAfter=5)
code_s    = S("C",  fontSize=8.0, leading=12, textColor=TEXT,  fontName="Courier",   spaceAfter=2, backColor=CODE_BG, borderPadding=(4,7,4,7))
dec_s     = S("D",  fontSize=8.8, leading=13, textColor=GREEN,  fontName="Courier",  leftIndent=10, spaceAfter=2)
note_s    = S("N",  fontSize=7.5, leading=11, textColor=SUBTEXT, fontName="Helvetica-Oblique", spaceBefore=3, spaceAfter=10)

def code_block(lines):
    out = []
    for ln in lines:
        safe = ln.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        out.append(Paragraph(safe, code_s))
    return out

# ── Table builders ────────────────────────────────────────────────────────────
def ref_table(data, col_widths, header_color, row_colors):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0),  header_color),
        ("TEXTCOLOR",    (0,0), (-1,0),  WHITE),
        ("FONTNAME",     (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,0),  8),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), row_colors),
        ("TEXTCOLOR",    (0,1), (-1,-1), TEXT),
        ("FONTNAME",     (0,1), (0,-1),  "Courier-Bold"),
        ("FONTSIZE",     (0,1), (0,-1),  7.5),
        ("FONTNAME",     (1,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",     (1,1), (-1,-1), 7.8),
        ("FONTNAME",     (3,1), (3,-1),  "Courier"),
        ("FONTSIZE",     (3,1), (3,-1),  7.2),
        ("TEXTCOLOR",    (0,1), (0,-1),  header_color),
        ("ALIGN",        (0,0), (-1,-1), "LEFT"),
        ("VALIGN",       (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",   (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0), (-1,-1), 4),
        ("LEFTPADDING",  (0,0), (-1,-1), 5),
        ("GRID",         (0,0), (-1,-1), 0.4, BORDER),
    ]))
    return t

# ══════════════════════════════════════════════════════════════════════════════
# NumPy reference table data
# ══════════════════════════════════════════════════════════════════════════════
NP_HEADER = ["Category", "Function / Method", "Description", "Example"]
NP_ROWS = [
    # Creation
    ["Creation", "np.array()",           "From list or nested list",          "np.array([[1,2],[3,4]])"],
    ["Creation", "np.zeros(shape)",      "All-zeros array",                   "np.zeros((3, 4))"],
    ["Creation", "np.ones(shape)",       "All-ones array",                    "np.ones((2, 3), dtype=int)"],
    ["Creation", "np.eye(n)",            "Identity matrix",                   "np.eye(4)"],
    ["Creation", "np.full(shape, val)",  "Fill with constant",                "np.full((2,2), 7)"],
    ["Creation", "np.arange(s,e,step)",  "Range like Python range()",         "np.arange(0, 10, 2)"],
    ["Creation", "np.linspace(s,e,n)",   "N evenly-spaced values",            "np.linspace(0, 1, 50)"],
    ["Creation", "np.random.randn()",    "Standard normal samples",           "np.random.randn(3, 4)"],
    ["Creation", "np.random.randint()",  "Random integers",                   "np.random.randint(0,10,(3,3))"],
    # Properties
    ["Properties", ".shape",             "Tuple of dimensions",               "a.shape  # (3, 4)"],
    ["Properties", ".dtype",             "Element data type",                 "a.dtype  # float64"],
    ["Properties", ".ndim",              "Number of axes",                    "a.ndim   # 2"],
    ["Properties", ".size",              "Total number of elements",          "a.size   # 12"],
    ["Properties", ".T",                 "Transpose (view)",                  "a.T.shape  # (4, 3)"],
    # Indexing
    ["Indexing", "a[i, j]",              "Single element",                    "a[1, 2]"],
    ["Indexing", "a[r1:r2, c1:c2]",     "Slice rows and columns",            "a[1:3, ::2]"],
    ["Indexing", "a[mask]",              "Boolean mask filtering",            "a[a > 5]"],
    ["Indexing", "a[[0,2], :]",          "Fancy index (row list)",            "a[[0, 2], :]"],
    ["Indexing", "np.where(cond,x,y)",   "Element-wise conditional",          "np.where(a>0, a, 0)"],
    # Math / Aggregation
    ["Math", "np.sum / .sum(axis=)",     "Sum along axis",                    "a.sum(axis=0)"],
    ["Math", "np.mean / .mean()",        "Arithmetic mean",                   "a.mean(axis=1)"],
    ["Math", "np.std / .std()",          "Standard deviation",                "a.std(ddof=1)"],
    ["Math", "np.min / .max()",          "Min / max value",                   "a.min(), a.max()"],
    ["Math", "np.cumsum()",              "Cumulative sum",                    "np.cumsum(a, axis=0)"],
    ["Math", "np.clip(a, lo, hi)",       "Clamp values to range",             "np.clip(a, 0, 1)"],
    ["Math", "np.abs / np.sqrt",         "Element-wise ufuncs",               "np.abs(a)"],
    ["Math", "np.log / np.exp",          "Log and exponential",               "np.log(a + 1e-8)"],
    # Linear Algebra
    ["LinAlg", "a @ b  /  np.dot()",     "Matrix multiply",                   "a @ b  # (m,k)@(k,n)=(m,n)"],
    ["LinAlg", "np.linalg.inv(A)",       "Matrix inverse",                    "np.linalg.inv(A)"],
    ["LinAlg", "np.linalg.eig(A)",       "Eigenvalues and eigenvectors",      "vals, vecs = np.linalg.eig(A)"],
    ["LinAlg", "np.linalg.svd(A)",       "Singular value decomposition",      "U, S, Vt = np.linalg.svd(A)"],
    ["LinAlg", "np.linalg.norm(a)",      "Vector / matrix norm",              "np.linalg.norm(a, axis=1)"],
    ["LinAlg", "np.linalg.solve(A, b)",  "Solve linear system Ax=b",          "x = np.linalg.solve(A, b)"],
    # Manipulation
    ["Manip", "a.reshape(shape)",        "Change shape (no copy)",            "a.reshape(2, -1)"],
    ["Manip", "np.transpose(a, axes)",   "Reorder axes",                      "np.transpose(a, (0,2,1))"],
    ["Manip", "np.concatenate()",        "Join along existing axis",          "np.concatenate([a,b], axis=0)"],
    ["Manip", "np.vstack / hstack",      "Stack vertically / horizontally",   "np.vstack([a, b])"],
    ["Manip", "np.split(a, n, axis)",    "Split into sub-arrays",             "np.split(a, 3, axis=1)"],
    ["Manip", "np.expand_dims(a, ax)",   "Insert new axis",                   "a[np.newaxis, :]"],
    ["Manip", "np.squeeze(a)",           "Remove size-1 axes",                "np.squeeze(a)"],
    ["Manip", "a.flatten() / .ravel()",  "Collapse to 1-D",                   "a.flatten()  # copy"],
]

# ══════════════════════════════════════════════════════════════════════════════
# Pandas reference table data
# ══════════════════════════════════════════════════════════════════════════════
PD_HEADER = ["Category", "Function / Method", "Description", "Example"]
PD_ROWS = [
    # Creation
    ["Creation", "pd.DataFrame(dict)",   "From dict of lists",                "pd.DataFrame({'A':[1,2],'B':[3,4]})"],
    ["Creation", "pd.Series(list)",      "1-D labeled array",                 "pd.Series([10,20,30], name='x')"],
    # IO
    ["IO", "pd.read_csv(path)",          "Load CSV file",                     "pd.read_csv('data.csv', index_col=0)"],
    ["IO", "pd.read_excel(path)",        "Load Excel file",                   "pd.read_excel('f.xlsx', sheet_name=0)"],
    ["IO", "pd.read_json / read_parquet","Load JSON / Parquet",               "pd.read_parquet('f.parquet')"],
    ["IO", "df.to_csv(path)",            "Save to CSV",                       "df.to_csv('out.csv', index=False)"],
    # Inspection
    ["Inspect", "df.head(n) / .tail(n)", "First / last n rows",               "df.head(10)"],
    ["Inspect", "df.info()",             "Dtypes + null counts",               "df.info()"],
    ["Inspect", "df.describe()",         "Summary stats",                     "df.describe(include='all')"],
    ["Inspect", "df.shape / .columns",   "Dimensions / column names",         "df.shape  # (rows, cols)"],
    ["Inspect", "df.dtypes",             "Data types per column",             "df.dtypes"],
    ["Inspect", "df.value_counts()",     "Frequency of unique values",        "df['cat'].value_counts()"],
    # Selection
    ["Select", "df['col']",              "Single column (Series)",            "df['price']"],
    ["Select", "df[['a','b']]",          "Multiple columns (DataFrame)",      "df[['A', 'B']]"],
    ["Select", "df.loc[row, col]",       "Label-based access",                "df.loc[0:5, 'A':'C']"],
    ["Select", "df.iloc[row, col]",      "Position-based access",             "df.iloc[0:5, 1:3]"],
    ["Select", "df.at / df.iat",         "Single cell (fast)",                "df.at[0, 'col']"],
    ["Select", "df[boolean_mask]",       "Boolean filter rows",               "df[df['score'] > 0.5]"],
    ["Select", "df.query(expr)",         "SQL-like string filter",            "df.query('score > 0.5 and age < 30')"],
    # Cleaning
    ["Clean", "df.dropna()",             "Drop rows with NaN",                "df.dropna(subset=['A'])"],
    ["Clean", "df.fillna(val)",          "Fill NaN with value",               "df.fillna(df.mean())"],
    ["Clean", "df.astype(dtype)",        "Cast column dtype",                 "df['x'].astype(float)"],
    ["Clean", "df.rename(cols={})",      "Rename columns",                    "df.rename(columns={'a':'A'})"],
    ["Clean", "df.drop_duplicates()",    "Remove duplicate rows",             "df.drop_duplicates(subset=['id'])"],
    ["Clean", "df.replace(old, new)",    "Replace values",                    "df.replace(-1, np.nan)"],
    ["Clean", "df.clip(lo, hi)",         "Clamp values",                      "df['x'].clip(0, 100)"],
    # Aggregation
    ["Agg", "df.groupby(col).agg()",     "Group then aggregate",              "df.groupby('cat').agg({'v':'mean'})"],
    ["Agg", "df.groupby().transform()",  "Group-aware transform",             "df.groupby('g')['v'].transform('mean')"],
    ["Agg", "df.apply(func)",            "Apply function to col/row",         "df.apply(lambda x: x * 2)"],
    ["Agg", "df.pivot_table()",          "Pivot with aggregation",            "df.pivot_table(values='v',index='r',columns='c',aggfunc='mean')"],
    ["Agg", "df.resample(freq)",         "Time-series resampling",            "df.resample('M').mean()"],
    # Merging
    ["Merge", "pd.merge(df1, df2)",      "SQL-style join on key",             "pd.merge(df1, df2, on='id', how='left')"],
    ["Merge", "pd.concat([df1,df2])",    "Stack DataFrames",                  "pd.concat([df1,df2], ignore_index=True)"],
    ["Merge", "df.join(other)",          "Join on index",                     "df.join(other, how='inner')"],
    # String / DateTime
    ["Str/DT", "df['s'].str.contains()", "Regex/string match",               "df['name'].str.contains('Smith')"],
    ["Str/DT", "df['s'].str.split()",    "Split string into list",            "df['col'].str.split(',', expand=True)"],
    ["Str/DT", "pd.to_datetime(col)",    "Parse datetime strings",            "pd.to_datetime(df['date'])"],
    ["Str/DT", "df['dt'].dt.year/month", "Extract datetime components",       "df['dt'].dt.year"],
]

# ══════════════════════════════════════════════════════════════════════════════
# Per-topic examples
# ══════════════════════════════════════════════════════════════════════════════
NP_EXAMPLES = [
    ("Array Creation", "Flexible constructors for every use case.", [
        "import numpy as np",
        "a = np.array([[1, 2, 3], [4, 5, 6]])   # shape (2,3)",
        "z = np.zeros((3, 4), dtype=np.float32)",
        "r = np.arange(0, 1, 0.1)               # [0.0 0.1 ... 0.9]",
        "ls = np.linspace(0, 2*np.pi, 100)       # 100 pts from 0->2pi",
        "rng = np.random.default_rng(42)         # seeded generator",
        "noise = rng.standard_normal((128, 1024)) # IQ samples",
    ]),
    ("Indexing & Boolean Masks", "Zero-copy views and powerful boolean selection.", [
        "a = np.arange(12).reshape(3, 4)",
        "a[1, :]           # row 1 as 1-D array",
        "a[:, 2]           # column 2",
        "a[0:2, 1:3]       # 2x2 sub-matrix (view, no copy)",
        "a[a > 5]          # all elements > 5 (1-D result)",
        "a[a % 2 == 0] = 0  # zero out even elements in-place",
        "rows = np.where(a.sum(axis=1) > 10)    # row indices",
    ]),
    ("Math & Broadcasting", "Element-wise ops automatically broadcast shapes.", [
        "a = np.random.randn(4, 3)",
        "a.mean(axis=0)    # per-column mean, shape (3,)",
        "a.std(axis=1, keepdims=True)            # shape (4,1)",
        "norm = (a - a.mean(axis=0)) / a.std(axis=0)  # z-score",
        "# Broadcasting: (4,3) + (3,) works -- (3,) broadcasts to (4,3)",
        "a + np.array([10, 20, 30])",
        "np.clip(a, -2, 2) # clamp to [-2, 2]",
    ]),
    ("Linear Algebra", "Full BLAS/LAPACK backed linalg routines.", [
        "A = np.random.randn(4, 4)",
        "b = np.random.randn(4)",
        "x = np.linalg.solve(A, b)    # Ax = b",
        "vals, vecs = np.linalg.eig(A)",
        "U, S, Vt = np.linalg.svd(A, full_matrices=False)",
        "rank = np.linalg.matrix_rank(A)",
        "# Matrix multiply",
        "C = A @ A.T                  # (4,4)",
    ]),
    ("Array Manipulation", "Reshape, stack, and split without copying data.", [
        "a = np.arange(24)",
        "a.reshape(4, 6)              # shape (4,6)",
        "a.reshape(2, 3, -1)          # shape (2,3,4), -1 inferred",
        "a.reshape(4, 6).T            # shape (6,4), view",
        "np.vstack([a[:12], a[12:]])  # (2,12)",
        "np.concatenate([a, a], axis=0)  # (48,)",
        "chunks = np.split(a, 4)      # list of 4 arrays of size 6",
    ]),
]

PD_EXAMPLES = [
    ("Creating DataFrames", "Build from dicts, NumPy arrays, or CSV files.", [
        "import pandas as pd, numpy as np",
        "df = pd.DataFrame({'mod': ['BPSK','QPSK'], 'snr': [5.0, 10.0], 'acc': [0.72, 0.91]})",
        "# From numpy array",
        "arr = np.random.randn(100, 3)",
        "df = pd.DataFrame(arr, columns=['I','Q','label'])",
        "# From CSV",
        "df = pd.read_csv('results.csv', index_col=0)",
        "df.head(3)",
    ]),
    ("Selection & Filtering", "loc/iloc for label vs position; query for readable filters.", [
        "df['snr']                    # Series (column)",
        "df[['mod', 'snr']]           # DataFrame (two columns)",
        "df.loc[0:5, 'mod':'snr']     # label-based inclusive slice",
        "df.iloc[0:5, 1:3]           # position-based exclusive slice",
        "df[df['snr'] > 10]           # boolean mask",
        "df.query('snr > 10 and mod == \"QPSK\"')   # readable",
        "df.at[0, 'acc']              # fast single-cell",
    ]),
    ("Cleaning & Transformation", "Handle missing data, cast types, and rename.", [
        "df.info()                    # null counts + dtypes",
        "df.dropna(subset=['acc'])    # drop rows missing acc",
        "df.fillna({'snr': df['snr'].median()})  # fill NaN",
        "df['snr'] = df['snr'].astype(float)",
        "df.rename(columns={'acc': 'accuracy'}, inplace=True)",
        "df.drop_duplicates(subset=['mod', 'snr'], inplace=True)",
        "df['snr_norm'] = (df['snr'] - df['snr'].mean()) / df['snr'].std()",
    ]),
    ("GroupBy & Aggregation", "Split-apply-combine for group statistics.", [
        "# Mean accuracy per modulation",
        "df.groupby('mod')['accuracy'].mean()",
        "# Multiple aggregations",
        "df.groupby('mod').agg({'accuracy': ['mean','std'], 'snr': 'count'})",
        "# Group-aware z-score (transform keeps original index)",
        "df['acc_z'] = df.groupby('mod')['accuracy'].transform(",
        "    lambda x: (x - x.mean()) / x.std())",
        "# Pivot table",
        "df.pivot_table(values='accuracy', index='mod', columns='snr_bin', aggfunc='mean')",
    ]),
    ("Merging & Concatenation", "SQL-style joins and vertical stacking.", [
        "# Inner join on 'mod'",
        "merged = pd.merge(df1, df2, on='mod', how='inner')",
        "# Left join",
        "merged = pd.merge(df1, df2, on=['mod','snr'], how='left')",
        "# Stack experiments vertically",
        "combined = pd.concat([df_exp1, df_exp2], ignore_index=True)",
        "# Add experiment label",
        "combined = pd.concat([df1, df2], keys=['exp1','exp2'])",
        "combined.index.names = ['experiment', 'orig_idx']",
    ]),
    ("String & DateTime", "Vectorized string ops and time-series resampling.", [
        "# String operations",
        "df['mod'].str.upper()                  # 'BPSK' -> 'BPSK'",
        "df['mod'].str.contains('QAM')          # boolean mask",
        "df['label'].str.split('_', expand=True)  # split into cols",
        "# DateTime",
        "df['timestamp'] = pd.to_datetime(df['ts_str'])",
        "df['hour'] = df['timestamp'].dt.hour",
        "df.set_index('timestamp').resample('1H')['acc'].mean()",
    ]),
]

DECISION = [
    "Raw numeric computation (no labels needed)?           -> NumPy ndarray",
    "Labeled tabular data / mixed dtypes?                  -> pandas DataFrame",
    "Matrix math, linear algebra, FFT, signal processing?  -> NumPy",
    "Group-by, joins, pivot tables, time-series?           -> pandas",
    "Large homogeneous arrays for ML features?             -> NumPy (or torch.Tensor)",
    "Read CSV / Excel / Parquet and explore data?          -> pandas",
    "Need both? (common)                                   -> pandas stores, .values or .to_numpy() for NumPy ops",
]

# ══════════════════════════════════════════════════════════════════════════════
# Build story
# ══════════════════════════════════════════════════════════════════════════════
story = []

# ── Cover ─────────────────────────────────────────────────────────────────────
story.append(Spacer(1, 0.4*inch))
story.append(Paragraph("NumPy &amp; Pandas", title_s))
story.append(Paragraph("Reference Playbook  ·  Tables · Examples · Decision Guide", sub_s))
story.append(HRFlowable(width="100%", thickness=1.5, color=OCEAN, spaceAfter=14))

# ── NumPy reference table ─────────────────────────────────────────────────────
story.append(Paragraph("NumPy Reference Table", h1np_s))
story.append(Paragraph("Covers: array creation · properties · indexing · math · linear algebra · manipulation", body_s))
np_data = [NP_HEADER] + NP_ROWS
np_cw = [60, 120, 148, 165]
story.append(ref_table(np_data, np_cw, NP_BLUE, [WHITE, NP_BG]))

story.append(PageBreak())

# ── Pandas reference table ────────────────────────────────────────────────────
story.append(Paragraph("Pandas Reference Table", h1pd_s))
story.append(Paragraph("Covers: creation · IO · inspection · selection · cleaning · aggregation · merge · string/datetime", body_s))
pd_data = [PD_HEADER] + PD_ROWS
pd_cw = [55, 120, 145, 173]
story.append(ref_table(pd_data, pd_cw, PD_PURPLE, [WHITE, PD_BG]))

story.append(PageBreak())

# ── NumPy examples ────────────────────────────────────────────────────────────
story.append(Paragraph("NumPy — Examples", h1np_s))
for name, desc, lines in NP_EXAMPLES:
    block = [Paragraph(name, h2_s), Paragraph(desc, body_s)] + code_block(lines) + [Spacer(1,4)]
    story.append(KeepTogether(block))

story.append(PageBreak())

# ── Pandas examples ───────────────────────────────────────────────────────────
story.append(Paragraph("Pandas — Examples", h1pd_s))
for name, desc, lines in PD_EXAMPLES:
    block = [Paragraph(name, h2_s), Paragraph(desc, body_s)] + code_block(lines) + [Spacer(1,4)]
    story.append(KeepTogether(block))

# ── Decision guide ────────────────────────────────────────────────────────────
story.append(HRFlowable(width="100%", thickness=1, color=OCEAN, spaceBefore=12, spaceAfter=8))
story.append(Paragraph("NumPy vs Pandas — Quick Decision Guide", h1_s))
for line in DECISION:
    story.append(Paragraph(line, dec_s))

# ── Page template ─────────────────────────────────────────────────────────────
def page_template(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(OCEAN)
    canvas.setLineWidth(1.5)
    canvas.line(0.75*inch, letter[1]-0.52*inch, letter[0]-0.75*inch, letter[1]-0.52*inch)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(SUBTEXT)
    canvas.drawCentredString(letter[0]/2, 0.42*inch, f"NumPy & Pandas Playbook  |  Page {doc.page}")
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(0.75*inch, 0.58*inch, letter[0]-0.75*inch, 0.58*inch)
    canvas.restoreState()

doc.build(story, onFirstPage=page_template, onLaterPages=page_template)
print(f"PDF saved -> {OUTPUT}")
