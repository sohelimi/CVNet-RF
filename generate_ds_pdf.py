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
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus.flowables import Flowable

# ── Output path ──────────────────────────────────────────────────────────────
OUTPUT = str(Path(__file__).resolve().parent / "Python_Data_Structures_Playbook.pdf")

# ── Document ─────────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=letter,
    leftMargin=0.85 * inch,
    rightMargin=0.85 * inch,
    topMargin=0.9 * inch,
    bottomMargin=0.9 * inch,
)

# ── Colour palette ───────────────────────────────────────────────────────────
DARK_BG   = colors.white                 # white page background
CODE_BG   = colors.HexColor("#efefef")   # light gray for code blocks
ACCENT    = colors.HexColor("#1565c0")   # vibrant blue (readable on white)
GREEN     = colors.HexColor("#2e7d32")   # vibrant green (readable on white)
YELLOW    = colors.HexColor("#e65100")   # orange-amber (readable on white)
RED       = colors.HexColor("#c62828")
TEXT      = colors.HexColor("#1a1a1a")   # near-black body text
SUBTEXT   = colors.HexColor("#555555")
BORDER    = colors.HexColor("#bbbbbb")
WHITE     = colors.white

# ── Styles ───────────────────────────────────────────────────────────────────
base = getSampleStyleSheet()

def S(name, **kw):
    return ParagraphStyle(name, **kw)

title_style = S("MyTitle",
    fontSize=26, leading=32, textColor=ACCENT,
    fontName="Helvetica-Bold", spaceAfter=4, alignment=TA_CENTER)

subtitle_style = S("MySubtitle",
    fontSize=11, leading=14, textColor=SUBTEXT,
    fontName="Helvetica", spaceAfter=20, alignment=TA_CENTER)

h1 = S("H1",
    fontSize=16, leading=20, textColor=ACCENT,
    fontName="Helvetica-Bold", spaceBefore=18, spaceAfter=6)

h2 = S("H2",
    fontSize=12, leading=16, textColor=GREEN,
    fontName="Helvetica-Bold", spaceBefore=12, spaceAfter=4)

body = S("Body",
    fontSize=9.5, leading=14, textColor=TEXT,
    fontName="Helvetica", spaceAfter=6)

code_style = S("Code",
    fontSize=8.2, leading=12, textColor=colors.HexColor("#1a1a1a"),
    fontName="Courier", spaceAfter=2,
    backColor=CODE_BG, borderPadding=(5, 8, 5, 8))

bullet_style = S("Bullet",
    fontSize=9.5, leading=14, textColor=TEXT,
    fontName="Helvetica", leftIndent=14, spaceAfter=3,
    bulletIndent=4)

decision_style = S("Decision",
    fontSize=8.8, leading=13, textColor=GREEN,
    fontName="Courier", leftIndent=10, spaceAfter=2)

# ── Helper: code block ────────────────────────────────────────────────────────
def code_block(lines):
    """Return a list of Paragraph flowables for a code block."""
    blocks = []
    for line in lines:
        safe = (line
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;"))
        blocks.append(Paragraph(safe, code_style))
    return blocks

# ── Comparison table data ─────────────────────────────────────────────────────
TABLE_HEADER = ["Structure", "Ordered", "Mutable", "Dupes", "Indexed", "K-V", "Syntax", "Key Methods", "Best For"]

TABLE_DATA = [
    TABLE_HEADER,
    ["list",        "Yes", "Yes", "Yes", "int",      "No",  "[1,2]",            "append, pop, insert,\nremove, sort, reverse,\nindex, count, extend",    "General seqs, stacks"],
    ["tuple",       "Yes", "No",  "Yes", "int",      "No",  "(1,2)",            "index, count\n(read-only)",                                             "Immutable records, keys"],
    ["str",         "Yes", "No",  "Yes", "int",      "No",  '"ab"',             "split, join, replace,\nupper, lower, strip,\nfind, format, encode",     "Text, immutable seqs"],
    ["dict",        "Yes*","Yes", "Keys:No","key",   "Yes", "{k:v}",            "get, keys, values,\nitems, update, pop,\nsetdefault, del",              "Lookups, mappings"],
    ["set",         "No",  "Yes", "No",  "No",       "No",  "{1,2}",            "add, remove, discard,\npop, union, intersection,\ndifference, update",  "Uniqueness, membership"],
    ["frozenset",   "No",  "No",  "No",  "No",       "No",  "frozenset()",      "union, intersection,\ndifference, issubset\n(no mutation ops)",         "Immutable sets, keys"],
    ["deque",       "Yes", "Yes", "Yes", "int",      "No",  "deque([1])",       "append, appendleft,\npop, popleft,\nrotate, extend",                    "O(1) both-end ops"],
    ["heapq",       "Part","Yes", "Yes", "int",      "No",  "[] + heapify",     "heappush, heappop,\nheapify, nlargest,\nnsmallest",                     "Priority queues, top-N"],
    ["defaultdict", "Yes*","Yes", "Keys:No","key",   "Yes", "defaultdict(list)","(same as dict)\nget, pop, update,\nkeys, values, items",                "Auto-init values"],
    ["Counter",     "Yes*","Yes", "Keys:No","key",   "Yes", "Counter(iter)",    "most_common, update,\nsubtract, elements,\n+  -  &  |  ops",            "Frequency counts"],
    ["OrderedDict", "Yes", "Yes", "Keys:No","key",   "Yes", "OrderedDict()",    "move_to_end,\npopitem(last=),\n(all dict methods)",                     "Order-sensitive dicts"],
    ["namedtuple",  "Yes", "No",  "Yes", "int/name", "No",  "namedtuple(...)", "_replace, _asdict,\n_fields, _make\n(read-only fields)",                "Lightweight records"],
    ["dataclass",   "Yes", "Yes+","Yes", "No",       "No",  "@dataclass",       "fields(), asdict(),\nastuple(), replace()\n(from dataclasses module)",  "Structured records"],
    ["array",       "Yes", "Yes", "Yes", "int",      "No",  "array('i',[])",    "append, extend,\ninsert, remove,\npop, frombytes",                      "Typed numeric arrays"],
    ["bytearray",   "Yes", "Yes", "Yes", "int",      "No",  'bytearray(b"")',   "append, extend,\ninsert, pop,\ndecode, hex, replace",                  "Mutable binary data"],
]

def make_table():
    col_widths = [58, 36, 36, 36, 44, 26, 74, 120, 120]
    t = Table(TABLE_DATA, colWidths=col_widths, repeatRows=1)
    style = TableStyle([
        # Header row
        ("BACKGROUND",   (0, 0), (-1, 0),  ACCENT),
        ("TEXTCOLOR",    (0, 0), (-1, 0),  colors.white),
        ("FONTNAME",     (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0),  7.5),
        # Body rows alternating
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, CODE_BG]),
        ("TEXTCOLOR",    (0, 1), (-1, -1), TEXT),
        ("FONTNAME",     (0, 1), (0, -1),  "Courier-Bold"),
        ("FONTNAME",     (1, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",     (0, 1), (-1, -1), 7.2),
        # Key Methods column in Courier
        ("FONTNAME",     (7, 1), (7, -1),  "Courier"),
        ("FONTSIZE",     (7, 1), (7, -1),  6.8),
        ("ALIGN",        (0, 0), (-1, -1), "LEFT"),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ("LEFTPADDING",  (0, 0), (-1, -1), 4),
        ("GRID",         (0, 0), (-1, -1), 0.4, BORDER),
        # Structure name column — dark blue bold
        ("TEXTCOLOR",    (0, 1), (0, -1),  ACCENT),
    ])
    t.setStyle(style)
    return t

# ── Per-structure entries ─────────────────────────────────────────────────────
ENTRIES = [
    ("list", [
        "Ordered, mutable, allows duplicates. The workhorse sequence. Use as a general container or LIFO stack.",
        "nums = [3, 1, 4, 1, 5]",
        "nums.append(9)           # [3, 1, 4, 1, 5, 9]",
        "nums.pop(0)              # removes 3",
        "nums.sort()              # [1, 1, 4, 5, 9]",
        "nums[1:3]                # [1, 4]  -- slicing",
        "stack = []",
        "stack.append(1); stack.pop()   # LIFO",
    ]),
    ("tuple", [
        "Ordered, immutable, allows duplicates. Hashable -> valid dict keys. Perfect for structured records.",
        "point = (10, 20)",
        "x, y = point             # unpacking",
        "d = {point: 'origin'}    # valid dict key",
        "lat, lon = 37.7749, -122.4194",
    ]),
    ("str", [
        "Ordered, immutable sequence of characters. Rich built-in methods.",
        's = "hello world"',
        's.upper()                # "HELLO WORLD"',
        's.split()                # ["hello", "world"]',
        's.replace("world","RF")  # "hello RF"',
        '",".join(["a","b","c"])  # "a,b,c"',
        'f"SNR={10:.2f} dB"       # f-string formatting',
    ]),
    ("dict", [
        "Key-value mapping. Ordered by insertion (Python 3.7+). O(1) average lookup, insert, delete.",
        'mods = {"BPSK": 1, "QPSK": 2}',
        'mods["8PSK"] = 3         # insert',
        'mods.get("OOK", 0)       # safe get -> 0',
        'for k, v in mods.items(): ...',
        'del mods["QPSK"]',
    ]),
    ("set", [
        "Unordered, mutable, unique elements. O(1) membership test. Full set-algebra support.",
        "a = {1, 2, 3, 4}; b = {3, 4, 5, 6}",
        "a | b    # union      -> {1,2,3,4,5,6}",
        "a & b    # intersect  -> {3,4}",
        "a - b    # difference -> {1,2}",
        "a ^ b    # symmetric  -> {1,2,5,6}",
        "3 in a   # True -- O(1)",
    ]),
    ("frozenset", [
        "Immutable set. Hashable -> usable as dict key or set element.",
        "fs = frozenset([1, 2, 3])",
        "d = {fs: 'config'}       # valid dict key",
        "fs2 = frozenset([3, 4])",
        "fs & fs2                 # frozenset({3})",
    ]),
    ("deque  (collections)", [
        "Double-ended queue. O(1) append/pop from both ends. Use over list when rotating or sliding window.",
        "from collections import deque",
        "q = deque([1, 2, 3])",
        "q.appendleft(0)          # O(1)",
        "q.append(4)              # O(1)",
        "q.popleft()              # O(1)",
        "# sliding window of size 3",
        "window = deque(maxlen=3)",
        "for x in [1,2,3,4,5]: window.append(x)",
    ]),
    ("heapq", [
        "Min-heap over a plain list. O(log n) push/pop. Use for priority queues and top-N queries.",
        "import heapq",
        "h = [5, 1, 3]; heapq.heapify(h)  # [1,3,5]",
        "heapq.heappush(h, 0)     # push",
        "heapq.heappop(h)         # pop min -> 0",
        "heapq.nlargest(3, snrs)  # top-3",
        "# (priority, item) pattern",
        "tasks = []",
        "heapq.heappush(tasks, (1, 'preprocess'))",
        "heapq.heappop(tasks)     # (1, 'preprocess')",
    ]),
    ("defaultdict  (collections)", [
        "dict subclass that calls a factory for missing keys. Eliminates KeyError boilerplate.",
        "from collections import defaultdict",
        "by_class = defaultdict(list)",
        'for i, lbl in enumerate(labels):',
        '    by_class[lbl].append(i)',
        "counts = defaultdict(int)",
        "for lbl in labels: counts[lbl] += 1",
        "nested = defaultdict(lambda: defaultdict(int))",
        'nested["a"]["b"] += 1',
    ]),
    ("Counter  (collections)", [
        "dict subclass for counting hashable objects. Arithmetic on counts built-in.",
        "from collections import Counter",
        'labels = ["BPSK","QPSK","BPSK","QAM16"]',
        "c = Counter(labels)      # Counter({'BPSK':2,...})",
        "c.most_common(2)         # top-2 pairs",
        "c['OOK']                 # 0 -- no KeyError",
        "c + Counter({'BPSK':1})  # combine",
        "c - Counter({'BPSK':1})  # subtract",
    ]),
    ("OrderedDict  (collections)", [
        "dict that explicitly tracks insertion order and exposes order-manipulation methods.",
        "from collections import OrderedDict",
        "od = OrderedDict()",
        "od['first'] = 1; od['second'] = 2",
        "od.move_to_end('first')          # to back",
        "od.move_to_end('second', last=False)  # to front",
        "# LRU cache pattern",
        "cache = OrderedDict()",
        "def get(key):",
        "    if key in cache: cache.move_to_end(key)",
        "    return cache.get(key)",
    ]),
    ("namedtuple  (collections)", [
        "Immutable tuple subclass with named fields. Zero overhead vs plain tuple. Hashable.",
        "from collections import namedtuple",
        "Signal = namedtuple('Signal', ['mod','snr','bps'])",
        "s = Signal('QPSK', 10.5, 2)",
        "s.mod                    # 'QPSK'",
        "s[1]                     # 10.5  -- index still works",
        "s._asdict()              # OrderedDict",
        "s._replace(snr=15.0)     # new instance",
    ]),
    ("dataclass  (dataclasses)", [
        "Auto-generates __init__, __repr__, __eq__ from annotated fields. Use frozen=True for immutability.",
        "from dataclasses import dataclass, field",
        "@dataclass",
        "class Experiment:",
        "    name: str",
        "    accuracy: float",
        "    epochs: int = 50",
        "    tags: list = field(default_factory=list)",
        "    def summary(self): return f'{self.name}: {self.accuracy:.2%}'",
        "exp = Experiment('ComplexCNN', 0.923)",
        "@dataclass(frozen=True)  # immutable variant",
        "class Config:",
        "    lr: float = 1e-3",
    ]),
    ("array  (array module)", [
        "Typed, contiguous numeric array. More memory-efficient than list. Prefer numpy for math.",
        "from array import array",
        "# type codes: 'i'=int32  'f'=float32  'd'=float64",
        "ints   = array('i', [1, 2, 3, 4])",
        "floats = array('f', [1.1, 2.2, 3.3])",
        "ints.append(5)",
        "ints[0]                  # 1",
    ]),
    ("bytearray", [
        "Mutable sequence of bytes (0-255). Use for binary protocols, buffers, in-place manipulation.",
        'data = bytearray(b"\\x00\\x01\\x02\\x03")',
        "data[0] = 0xFF           # mutable",
        "data.append(0x04)",
        "bytes(data)              # back to immutable bytes",
        "iq_buf = bytearray(1024) # pre-allocated buffer",
    ]),
]

DECISION = [
    "Need ordered + mutable + duplicates?   -> list  or  deque (fast both-end ops)",
    "Need immutable sequence or dict key?   -> tuple  or  frozenset",
    "Need unique elements / set math?       -> set (mutable)  or  frozenset (immutable)",
    "Need key->value lookup?                -> dict | defaultdict | Counter | OrderedDict",
    "Need structured record?                -> namedtuple (immutable) | dataclass (mutable)",
    "Need priority / min-max efficiently?   -> heapq  (min-heap over a list)",
    "Need typed numeric array (not numpy)?  -> array  or  bytearray (binary)",
]

# ── Build story ───────────────────────────────────────────────────────────────
story = []

# Cover
story.append(Spacer(1, 0.5 * inch))
story.append(Paragraph("Python Data Structures", title_style))
story.append(Paragraph("Comparison Table &amp; Reference Examples", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=16))

# Comparison table
story.append(Paragraph("Comparison Table", h1))
story.append(make_table())
story.append(Paragraph(
    "* dict / defaultdict / Counter preserve insertion order (Python 3.7+).  "
    "+ dataclass is immutable when frozen=True.",
    S("Note", fontSize=7.5, leading=11, textColor=SUBTEXT,
      fontName="Helvetica-Oblique", spaceBefore=4, spaceAfter=12,
      backColor=colors.white)))

story.append(PageBreak())

# Per-structure examples
story.append(Paragraph("Examples", h1))

for name, lines in ENTRIES:
    desc = lines[0]
    code = lines[1:]
    block = [
        Paragraph(name, h2),
        Paragraph(desc, body),
    ] + code_block(code) + [Spacer(1, 4)]
    story.append(KeepTogether(block))

# Decision guide
story.append(HRFlowable(width="100%", thickness=0.8, color=ACCENT, spaceBefore=14, spaceAfter=10))
story.append(Paragraph("Quick Decision Guide", h1))
for line in DECISION:
    story.append(Paragraph(line, decision_style))

# ── Page template (white / print-friendly) ───────────────────────────────────
def light_page(canvas, doc):
    canvas.saveState()
    # thin accent rule at top
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.5)
    canvas.line(0.85 * inch, letter[1] - 0.55 * inch,
                letter[0] - 0.85 * inch, letter[1] - 0.55 * inch)
    # Footer
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(SUBTEXT)
    canvas.drawCentredString(letter[0] / 2, 0.45 * inch,
                             f"Python Data Structures Playbook  |  Page {doc.page}")
    # thin rule above footer
    canvas.setLineWidth(0.5)
    canvas.line(0.85 * inch, 0.6 * inch,
                letter[0] - 0.85 * inch, 0.6 * inch)
    canvas.restoreState()

# ── Build ─────────────────────────────────────────────────────────────────────
doc.build(story, onFirstPage=light_page, onLaterPages=light_page)
print(f"PDF saved -> {OUTPUT}")
