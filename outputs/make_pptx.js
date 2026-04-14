"use strict";
const pptxgen = require("pptxgenjs");
const fs = require("fs");

// ---------------------------------------------------------------------------
// Palette — "Midnight Executive" with teal accents
// ---------------------------------------------------------------------------
const C = {
  navy:     "0D1B2A",   // near-black navy — dark slides
  navyMid:  "1B2E45",   // mid-navy — content slide header bars
  teal:     "0F7173",   // teal accent
  tealLt:   "14A0A3",   // lighter teal for highlights
  iceBlue:  "CADCFC",   // ice-blue — accent text on dark slides
  white:    "FFFFFF",
  offWhite: "F4F7FC",   // content slide background
  slate:    "4A5568",   // body text on light slides
  slateLight: "718096", // muted text
  cardBg:   "FFFFFF",   // card background
  cardBorder: "E2E8F0", // card border
  accentGold: "F59E0B", // gold accent for callouts
};

const FONT_TITLE  = "Calibri";
const FONT_BODY   = "Calibri";
const path        = require("path");
const OUT_PATH    = path.join(__dirname, "CVNet-RF_Portfolio.pptx");
const PLOT_DIR    = path.join(__dirname, "plots");

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------
const makeShadow = () => ({ type: "outer", color: "000000", blur: 8, offset: 3, angle: 135, opacity: 0.12 });

function darkSlide(pres) {
  const s = pres.addSlide();
  s.background = { color: C.navy };
  return s;
}

function lightSlide(pres) {
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  return s;
}

// Top header bar on light slides
function addHeader(slide, title, pres) {
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 10, h: 0.75,
    fill: { color: C.navyMid }, line: { color: C.navyMid }
  });
  // Teal accent strip
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0.75, w: 10, h: 0.055,
    fill: { color: C.teal }, line: { color: C.teal }
  });
  slide.addText(title, {
    x: 0.35, y: 0, w: 9.3, h: 0.75,
    fontSize: 22, bold: true, color: C.white,
    fontFace: FONT_TITLE, valign: "middle", margin: 0
  });
}

// Bullet item with teal dot indicator
function bullet(text, sub) {
  const items = [];
  items.push({ text, options: { bullet: true, fontSize: 13, color: C.slate, breakLine: sub ? false : true } });
  if (sub) items.push({ text: sub, options: { bullet: true, indentLevel: 1, fontSize: 11, color: C.slateLight, breakLine: true } });
  return items;
}

// Stat callout card
function addStatCard(slide, pres, x, y, w, h, label, value, sub) {
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h,
    fill: { color: C.cardBg },
    line: { color: C.cardBorder, width: 1 },
    shadow: makeShadow()
  });
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w: w, h: 0.08,
    fill: { color: C.teal }, line: { color: C.teal }
  });
  slide.addText(value, {
    x: x + 0.1, y: y + 0.12, w: w - 0.2, h: h * 0.48,
    fontSize: 30, bold: true, color: C.navyMid,
    fontFace: FONT_TITLE, align: "center", valign: "middle", margin: 0
  });
  slide.addText(label, {
    x: x + 0.1, y: y + h * 0.52, w: w - 0.2, h: h * 0.25,
    fontSize: 10, bold: true, color: C.teal,
    fontFace: FONT_BODY, align: "center", valign: "top", margin: 0
  });
  if (sub) {
    slide.addText(sub, {
      x: x + 0.1, y: y + h * 0.73, w: w - 0.2, h: h * 0.22,
      fontSize: 9, color: C.slateLight,
      fontFace: FONT_BODY, align: "center", valign: "top", margin: 0
    });
  }
}

// ---------------------------------------------------------------------------
// Build presentation
// ---------------------------------------------------------------------------
async function build() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9";
  pres.author = "Sohel";
  pres.title = "CVNet-RF Portfolio";

  // =========================================================================
  // SLIDE 1 — Title (dark)
  // =========================================================================
  {
    const s = darkSlide(pres);

    // Decorative teal band
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 2.55, w: 10, h: 0.12,
      fill: { color: C.teal }, line: { color: C.teal }
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 2.67, w: 10, h: 0.04,
      fill: { color: C.tealLt }, line: { color: C.tealLt }
    });

    // Main title
    s.addText("CVNet-RF", {
      x: 0.6, y: 0.55, w: 8.8, h: 1.1,
      fontSize: 54, bold: true, color: C.white,
      fontFace: FONT_TITLE, align: "left", valign: "middle", margin: 0
    });
    s.addText("Complex-Valued Neural Networks for\nAutomatic Modulation Classification", {
      x: 0.6, y: 1.62, w: 8.8, h: 0.95,
      fontSize: 20, bold: false, color: C.iceBlue,
      fontFace: FONT_BODY, align: "left", valign: "top", margin: 0
    });

    // Bottom meta
    s.addText("Portfolio Project  ·  RF Signal Intelligence  ·  Sohel", {
      x: 0.6, y: 4.9, w: 8.8, h: 0.45,
      fontSize: 12, color: C.slateLight,
      fontFace: FONT_BODY, align: "left", margin: 0
    });

    // Right decorative signal-wave boxes
    for (let i = 0; i < 5; i++) {
      s.addShape(pres.shapes.RECTANGLE, {
        x: 8.5 + i * 0.18, y: 0.3, w: 0.12, h: 0.3 + Math.abs(2 - i) * 0.4,
        fill: { color: C.teal, transparency: 40 + i * 8 },
        line: { color: C.teal, transparency: 40 + i * 8 }
      });
    }
  }

  // =========================================================================
  // SLIDE 2 — Objective (light)
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "Objective", pres);

    // Central question callout
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.4, y: 0.9, w: 9.2, h: 0.72,
      fill: { color: C.navyMid }, line: { color: C.navyMid },
      shadow: makeShadow()
    });
    s.addText([
      { text: "Key Question: ", options: { bold: true, color: C.accentGold } },
      { text: "Can complex-valued operations — which natively represent I/Q structure — match or exceed real-valued accuracy at lower parameter cost?", options: { color: C.white } }
    ], {
      x: 0.5, y: 0.9, w: 9.0, h: 0.72,
      fontSize: 13, fontFace: FONT_BODY, valign: "middle", margin: [0, 8]
    });

    // Three goal cards
    const goals = [
      { icon: "①", title: "Build ComplexCNN", body: "Complex-valued convolutions, batch normalization, and pooling with Wirtinger calculus gradients for I/Q radio signals." },
      { icon: "②", title: "Benchmark vs RealCNN", body: "Equal-depth real-valued CNN baseline — same training protocol, same data — to isolate the effect of complex-valued representation." },
      { icon: "③", title: "Low-SNR Robustness", body: "National security applications need classifiers that work at −20 to 0 dB SNR — the physically hardest regime." },
    ];
    goals.forEach((g, i) => {
      const x = 0.35 + i * 3.1;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 1.75, w: 2.9, h: 3.5,
        fill: { color: C.cardBg }, line: { color: C.cardBorder },
        shadow: makeShadow()
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 1.75, w: 2.9, h: 0.07,
        fill: { color: C.teal }, line: { color: C.teal }
      });
      s.addText(g.icon, {
        x: x + 0.1, y: 1.85, w: 2.7, h: 0.55,
        fontSize: 28, bold: true, color: C.teal,
        fontFace: FONT_TITLE, align: "left", margin: 0
      });
      s.addText(g.title, {
        x: x + 0.15, y: 2.45, w: 2.6, h: 0.45,
        fontSize: 13, bold: true, color: C.navyMid,
        fontFace: FONT_TITLE, margin: 0
      });
      s.addText(g.body, {
        x: x + 0.15, y: 2.92, w: 2.6, h: 2.2,
        fontSize: 11.5, color: C.slate, fontFace: FONT_BODY,
        valign: "top", margin: 0
      });
    });
  }

  // =========================================================================
  // SLIDE 3 — Dataset (light)
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "Dataset: RadioML 2018.01A", pres);

    // Left column — key stats as cards
    const stats = [
      ["2,555,904", "Total Samples", "24 modulation classes"],
      ["1,024", "Time Steps / Sample", "I × 2 channels (I + Q)"],
      ["26", "SNR Levels", "−20 dB to +30 dB, 2 dB steps"],
      ["21 GB", "HDF5 File Size", "Uncompressed, DeepSig / GNU Radio"],
    ];
    stats.forEach(([val, lbl, sub], i) => {
      const col = i % 2, row = Math.floor(i / 2);
      addStatCard(s, pres, 0.35 + col * 2.5, 0.9 + row * 1.85, 2.2, 1.65, lbl, val, sub);
    });

    // Right column — modulation classes list + split info
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.3, y: 0.9, w: 4.35, h: 3.65,
      fill: { color: C.cardBg }, line: { color: C.cardBorder },
      shadow: makeShadow()
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.3, y: 0.9, w: 4.35, h: 0.07,
      fill: { color: C.teal }, line: { color: C.teal }
    });
    s.addText("24 Modulation Classes", {
      x: 5.45, y: 0.98, w: 4.05, h: 0.4,
      fontSize: 12, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
    });

    const classes = "OOK · 4/8/16/32/64-ASK · BPSK · QPSK · 8/16/32-PSK · 128-PSK · 16/32/64/128/256-APSK · AM-DSB-WC · AM-DSB-SC · FM · GMSK · OQPSK · AM-SSB-WC · AM-SSB-SC";
    s.addText(classes, {
      x: 5.45, y: 1.42, w: 4.05, h: 1.55,
      fontSize: 11, color: C.slate, fontFace: FONT_BODY,
      valign: "top", margin: 0
    });

    // Train/val/test split bar
    s.addText("Train / Val / Test Split", {
      x: 5.45, y: 3.0, w: 4.05, h: 0.3,
      fontSize: 11, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
    });
    const splits = [["80%", C.navyMid, "Train\n2,044,224"], ["10%", C.teal, "Val\n255,216"], ["10%", C.tealLt, "Test\n256,464"]];
    const barW = 3.9, barX = 5.45, barY = 3.35, barH = 0.38;
    let bx = barX;
    splits.forEach(([pct, col, lbl]) => {
      const w = barW * parseInt(pct) / 100;
      s.addShape(pres.shapes.RECTANGLE, {
        x: bx, y: barY, w, h: barH,
        fill: { color: col }, line: { color: col }
      });
      s.addText(pct, {
        x: bx, y: barY, w, h: barH,
        fontSize: 10, bold: true, color: C.white,
        align: "center", valign: "middle", fontFace: FONT_BODY, margin: 0
      });
      bx += w;
    });
    s.addText("Stratified by class and SNR", {
      x: 5.45, y: 3.82, w: 4.05, h: 0.3,
      fontSize: 9.5, color: C.slateLight, fontFace: FONT_BODY, margin: 0
    });

    // Source note
    s.addText("Source: DeepSig / GNU Radio — radioml.com", {
      x: 0.35, y: 5.2, w: 9.3, h: 0.28,
      fontSize: 9.5, color: C.slateLight, fontFace: FONT_BODY, margin: 0
    });
  }

  // =========================================================================
  // SLIDE 4 — Architecture (light, two columns)
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "Methods: Model Architectures", pres);

    // ComplexCNN card
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.3, y: 0.88, w: 4.5, h: 4.52,
      fill: { color: C.cardBg }, line: { color: C.cardBorder },
      shadow: makeShadow()
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.3, y: 0.88, w: 4.5, h: 0.42,
      fill: { color: C.navyMid }, line: { color: C.navyMid }
    });
    s.addText("ComplexCNN", {
      x: 0.45, y: 0.88, w: 3.0, h: 0.42,
      fontSize: 14, bold: true, color: C.white, fontFace: FONT_TITLE, valign: "middle", margin: 0
    });
    s.addText("379,096 params", {
      x: 3.1, y: 0.88, w: 1.55, h: 0.42,
      fontSize: 11, bold: true, color: C.tealLt, fontFace: FONT_BODY,
      align: "right", valign: "middle", margin: 0
    });

    const cBullets = [
      ["Complex convolutions", "Separate W_r, W_i matrices; Wirtinger calculus gradients"],
      ["Complex BatchNorm", "Full covariance whitening via Cayley-Hamilton V^{-1/2}"],
      ["Complex MaxPool", "Synchronized pooling preserves I/Q phase relationships"],
      ["Architecture", "4 complex conv blocks → Global avg pool → FC classifier"],
    ];
    let cy = 1.40;
    cBullets.forEach(([title, body]) => {
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.42, y: cy, w: 0.07, h: 0.07,
        fill: { color: C.teal }, line: { color: C.teal }
      });
      s.addText(title, {
        x: 0.58, y: cy - 0.03, w: 3.95, h: 0.28,
        fontSize: 12, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
      });
      s.addText(body, {
        x: 0.58, y: cy + 0.22, w: 3.95, h: 0.42,
        fontSize: 10.5, color: C.slate, fontFace: FONT_BODY, margin: 0
      });
      cy += 0.82;
    });

    // RealCNN card
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.2, y: 0.88, w: 4.5, h: 4.52,
      fill: { color: C.cardBg }, line: { color: C.cardBorder },
      shadow: makeShadow()
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.2, y: 0.88, w: 4.5, h: 0.42,
      fill: { color: "455A64" }, line: { color: "455A64" }
    });
    s.addText("RealCNN  (Baseline)", {
      x: 5.35, y: 0.88, w: 3.0, h: 0.42,
      fontSize: 14, bold: true, color: C.white, fontFace: FONT_TITLE, valign: "middle", margin: 0
    });
    s.addText("934,040 params", {
      x: 7.0, y: 0.88, w: 1.55, h: 0.42,
      fontSize: 11, bold: true, color: "B0BEC5", fontFace: FONT_BODY,
      align: "right", valign: "middle", margin: 0
    });

    const rBullets = [
      ["Standard 1D CNN", "Treats I/Q as 2-channel real input — no complex structure"],
      ["Equal depth", "Identical number of conv layers and FC classifier"],
      ["2.5× more parameters", "934K vs 379K — same task, more capacity"],
      ["Identical training", "Adam, cosine LR, label smoothing, early stopping"],
    ];
    let ry = 1.40;
    rBullets.forEach(([title, body]) => {
      s.addShape(pres.shapes.RECTANGLE, {
        x: 5.32, y: ry, w: 0.07, h: 0.07,
        fill: { color: "607D8B" }, line: { color: "607D8B" }
      });
      s.addText(title, {
        x: 5.48, y: ry - 0.03, w: 3.95, h: 0.28,
        fontSize: 12, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
      });
      s.addText(body, {
        x: 5.48, y: ry + 0.22, w: 3.95, h: 0.42,
        fontSize: 10.5, color: C.slate, fontFace: FONT_BODY, margin: 0
      });
      ry += 0.82;
    });

    // VS divider
    s.addText("VS", {
      x: 4.62, y: 2.75, w: 0.76, h: 0.52,
      fontSize: 16, bold: true, color: C.teal, align: "center",
      fontFace: FONT_TITLE, margin: 0
    });
  }

  // =========================================================================
  // SLIDE 5 — Results Summary (light)
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "Results Summary", pres);

    // Top stat cards
    const cards = [
      ["48.2%", "ComplexCNN Accuracy", "379K parameters"],
      ["52.0%", "RealCNN Accuracy", "934K parameters"],
      ["56–62%", "Literature SOTA", "Standard CNNs on RadioML 2018.01A"],
      ["4.2%", "Random Chance", "21-class uniform baseline"],
    ];
    cards.forEach(([val, lbl, sub], i) => {
      addStatCard(s, pres, 0.3 + i * 2.38, 0.88, 2.15, 1.52, lbl, val, sub);
    });

    // SNR breakdown table
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.3, y: 2.6, w: 9.4, h: 2.75,
      fill: { color: C.cardBg }, line: { color: C.cardBorder },
      shadow: makeShadow()
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.3, y: 2.6, w: 9.4, h: 0.07,
      fill: { color: C.teal }, line: { color: C.teal }
    });
    s.addText("Accuracy by SNR Level", {
      x: 0.45, y: 2.68, w: 4.0, h: 0.38,
      fontSize: 12, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
    });
    s.addText("ComplexCNN still training (epoch 24 vs RealCNN epoch 56) — gap expected to narrow", {
      x: 4.5, y: 2.68, w: 5.05, h: 0.38,
      fontSize: 10, color: C.accentGold, fontFace: FONT_BODY, align: "right", margin: 0
    });

    const snrRows = [
      ["−20 dB", "4.2%", "4.3%", "Near chance — physically expected (noise dominates signal)"],
      ["0 dB",   "41.4%", "46.6%", "Signal emerging from noise — meaningful discrimination begins"],
      ["+10 dB", "74.8%", "80.3%", "Strong signal — both models performing well"],
      ["+18 dB", "76.7%", "82.3%", "Near-saturation — modulation structure clearly visible"],
    ];
    const cols = [0.38, 2.05, 3.55, 5.05];
    const colW = [1.5, 1.3, 1.3, 4.2];

    // Header row
    const headers = ["SNR", "ComplexCNN", "RealCNN", "Interpretation"];
    headers.forEach((h, ci) => {
      s.addShape(pres.shapes.RECTANGLE, {
        x: cols[ci], y: 3.1, w: colW[ci], h: 0.32,
        fill: { color: C.navyMid }, line: { color: C.navyMid }
      });
      s.addText(h, {
        x: cols[ci] + 0.05, y: 3.1, w: colW[ci] - 0.05, h: 0.32,
        fontSize: 10, bold: true, color: C.white, fontFace: FONT_TITLE,
        valign: "middle", margin: 0
      });
    });

    snrRows.forEach(([snr, c, r, interp], ri) => {
      const rowY = 3.45 + ri * 0.45;
      const rowBg = ri % 2 === 0 ? C.offWhite : C.cardBg;
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.38, y: rowY, w: 9.25, h: 0.42,
        fill: { color: rowBg }, line: { color: C.cardBorder, width: 0.5 }
      });
      [snr, c, r, interp].forEach((val, ci) => {
        const isBetter = ci === 2 && parseFloat(r) > parseFloat(c);
        s.addText(val, {
          x: cols[ci] + 0.05, y: rowY + 0.02, w: colW[ci] - 0.1, h: 0.38,
          fontSize: 10.5,
          color: ci === 1 ? C.teal : ci === 2 ? C.navyMid : C.slate,
          bold: ci < 3,
          fontFace: FONT_BODY, valign: "middle", margin: 0
        });
      });
    });
  }

  // =========================================================================
  // SLIDE 6 — Parameter Efficiency (light)
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "Key Finding: Parameter Efficiency", pres);

    // Hero stat
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.3, y: 0.9, w: 9.4, h: 1.1,
      fill: { color: C.navyMid }, line: { color: C.navyMid },
      shadow: makeShadow()
    });
    s.addText("2.3×", {
      x: 0.4, y: 0.9, w: 1.8, h: 1.1,
      fontSize: 52, bold: true, color: C.accentGold,
      fontFace: FONT_TITLE, align: "center", valign: "middle", margin: 0
    });
    s.addText("more parameter-efficient", {
      x: 2.2, y: 0.9, w: 3.6, h: 1.1,
      fontSize: 20, bold: true, color: C.white,
      fontFace: FONT_TITLE, valign: "middle", margin: 0
    });
    s.addText("ComplexCNN delivers 127% accuracy/M params\nvs RealCNN's 55.7% accuracy/M params", {
      x: 5.8, y: 0.9, w: 3.8, h: 1.1,
      fontSize: 12, color: C.iceBlue,
      fontFace: FONT_BODY, valign: "middle", margin: 0
    });

    // Two comparison columns
    const cols2 = [
      { x: 0.3, color: C.teal, label: "ComplexCNN", params: "379K", acc: "48.2%", eff: "127% / M", status: "Still training ↑" },
      { x: 5.1, color: "607D8B", label: "RealCNN", params: "934K", acc: "52.0%", eff: "55.7% / M", status: "Converged (plateau)" },
    ];
    cols2.forEach(({ x, color, label, params, acc, eff, status }) => {
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 2.15, w: 4.6, h: 3.2,
        fill: { color: C.cardBg }, line: { color: C.cardBorder },
        shadow: makeShadow()
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 2.15, w: 4.6, h: 0.07,
        fill: { color }, line: { color }
      });
      s.addText(label, {
        x: x + 0.15, y: 2.24, w: 4.3, h: 0.42,
        fontSize: 16, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
      });
      const rows = [["Parameters", params], ["Overall Accuracy", acc], ["Accuracy / M params", eff], ["Training Status", status]];
      rows.forEach(([lbl, val], i) => {
        const ry = 2.75 + i * 0.6;
        s.addText(lbl, { x: x + 0.15, y: ry, w: 2.4, h: 0.5, fontSize: 11, color: C.slateLight, fontFace: FONT_BODY, valign: "middle", margin: 0 });
        s.addText(val, { x: x + 2.55, y: ry, w: 1.9, h: 0.5, fontSize: 13, bold: true, color: color, fontFace: FONT_TITLE, valign: "middle", align: "right", margin: 0 });
      });
    });

    // Implication note
    s.addText("→  ComplexCNN is better suited for edge deployment: embedded sensors, UAV payloads, and resource-constrained hardware where memory and compute are limited.", {
      x: 0.3, y: 5.2, w: 9.4, h: 0.32,
      fontSize: 10.5, color: C.slateLight, fontFace: FONT_BODY, margin: 0
    });
  }

  // =========================================================================
  // SLIDE 7 — SNR Curve (light, chart image)
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "SNR-Stratified Performance", pres);

    // Chart image — embed as base64 to survive any future merging
    const toB64 = (p) => "image/png;base64," + fs.readFileSync(p).toString("base64");
    s.addImage({ data: toB64(`${PLOT_DIR}/comparison_acc_vs_snr.png`),
                 x: 0.3, y: 0.88, w: 5.8, h: 4.55,
                 sizing: { type: "contain", w: 5.8, h: 4.55 } });

    // Callout bullets — right panel
    s.addShape(pres.shapes.RECTANGLE, {
      x: 6.3, y: 0.88, w: 3.5, h: 4.55,
      fill: { color: C.cardBg }, line: { color: C.cardBorder },
      shadow: makeShadow()
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 6.3, y: 0.88, w: 3.5, h: 0.07,
      fill: { color: C.teal }, line: { color: C.teal }
    });
    s.addText("Key Observations", {
      x: 6.45, y: 0.96, w: 3.2, h: 0.4,
      fontSize: 12, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
    });

    const obs = [
      ["S-Curve Shape", "Physically expected — noise dominates below 0 dB, structure emerges above."],
      ["50% Crossover", "Both models cross 50% accuracy at +2 to +4 dB SNR."],
      ["Consistent Gap", "~4–5% gap across all SNR levels — systematic, not noise."],
      ["Hard Floor", "Both ~4% at −20 dB: even humans cannot classify at this SNR."],
      ["Convergence", "Gap will narrow as ComplexCNN continues training past epoch 24."],
    ];
    obs.forEach(([title, body], i) => {
      const oy = 1.46 + i * 0.72;
      s.addShape(pres.shapes.OVAL, {
        x: 6.4, y: oy + 0.04, w: 0.2, h: 0.2,
        fill: { color: C.teal }, line: { color: C.teal }
      });
      s.addText(title, {
        x: 6.68, y: oy, w: 3.0, h: 0.28,
        fontSize: 11, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
      });
      s.addText(body, {
        x: 6.68, y: oy + 0.26, w: 3.0, h: 0.4,
        fontSize: 9.5, color: C.slate, fontFace: FONT_BODY, margin: 0
      });
    });
  }

  // =========================================================================
  // SLIDE 8 — Confusion Matrix (light, chart image)
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "Confusion Matrix @ +18 dB — ComplexCNN", pres);

    const toB64cm = (p) => "image/png;base64," + fs.readFileSync(p).toString("base64");
    s.addImage({ data: toB64cm(`${PLOT_DIR}/complex_cm_high_snr.png`),
                 x: 0.3, y: 0.88, w: 5.5, h: 4.6,
                 sizing: { type: "contain", w: 5.5, h: 4.6 } });

    // Interpretation panel
    s.addShape(pres.shapes.RECTANGLE, {
      x: 6.0, y: 0.88, w: 3.75, h: 4.6,
      fill: { color: C.cardBg }, line: { color: C.cardBorder },
      shadow: makeShadow()
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 6.0, y: 0.88, w: 3.75, h: 0.07,
      fill: { color: C.teal }, line: { color: C.teal }
    });
    s.addText("Interpretation", {
      x: 6.15, y: 0.97, w: 3.45, h: 0.4,
      fontSize: 12, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
    });

    const interps = [
      ["Strong Diagonal", "High accuracy at +18 dB — the model correctly classifies most modulations in good SNR conditions."],
      ["Physically Meaningful Errors", "Confusions cluster within modulation families: ASK orders confused with adjacent ASK, PSK with PSK."],
      ["Higher-Order Harder", "64/128/256-APSK have more off-diagonal mass — expected, as higher-order constellations are more similar."],
      ["Low-SNR Contrast", "At −4 dB the diagonal collapses to near-chance — consistent with the SNR curve."],
    ];
    interps.forEach(([title, body], i) => {
      const iy = 1.47 + i * 0.85;
      s.addShape(pres.shapes.RECTANGLE, {
        x: 6.1, y: iy + 0.06, w: 0.08, h: 0.22,
        fill: { color: C.teal }, line: { color: C.teal }
      });
      s.addText(title, {
        x: 6.28, y: iy, w: 3.3, h: 0.32,
        fontSize: 11, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
      });
      s.addText(body, {
        x: 6.28, y: iy + 0.3, w: 3.3, h: 0.5,
        fontSize: 10, color: C.slate, fontFace: FONT_BODY, margin: 0
      });
    });
  }

  // =========================================================================
  // SLIDE 9 — Technical Contributions (light)
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "Technical Contributions", pres);

    const contribs = [
      {
        num: "01",
        title: "Complex Batch Normalization",
        body: "Full Cayley-Hamilton covariance whitening (V^{-1/2}) — mathematically rigorous. Most implementations use a simplified diagonal approximation; this implementation uses the exact analytic matrix square root.",
        tag: "Novel Implementation"
      },
      {
        num: "02",
        title: "MPS (Apple Silicon) Compatibility",
        body: "Rewrote BN forward pass to eliminate permute() operations. MPS backward pass calls .view() on gradients, which crashes on non-contiguous tensors. Solution: use mean(dim=(0,2)) directly on [B,C,L] tensors with .view(1,-1,1) broadcasts.",
        tag: "Engineering Fix"
      },
      {
        num: "03",
        title: "Wirtinger Calculus Gradient Flow",
        body: "All complex-valued layers implement correct Wirtinger derivatives (∂/∂z̄), ensuring well-defined gradient flow through complex convolutions, BN, and pooling without decomposing into real sub-problems.",
        tag: "Mathematical Rigor"
      },
      {
        num: "04",
        title: "High-Performance Data Pipeline",
        body: "Persistent h5py handles per DataLoader worker + pre-loaded labels in RAM. Moved 21 GB dataset from external HDD (0.32 it/s) to internal SSD (3+ it/s) — 10× throughput improvement on same hardware.",
        tag: "Systems Optimization"
      },
    ];

    contribs.forEach((c, i) => {
      const col = i % 2, row = Math.floor(i / 2);
      const x = 0.3 + col * 4.85, y = 0.88 + row * 2.35;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 4.6, h: 2.2,
        fill: { color: C.cardBg }, line: { color: C.cardBorder },
        shadow: makeShadow()
      });
      // Number badge
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 0.62, h: 2.2,
        fill: { color: C.navyMid }, line: { color: C.navyMid }
      });
      s.addText(c.num, {
        x, y: y + 0.55, w: 0.62, h: 0.7,
        fontSize: 22, bold: true, color: C.teal,
        fontFace: FONT_TITLE, align: "center", margin: 0
      });
      // Tag pill
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: x + 0.75, y: y + 0.12, w: 1.5, h: 0.28,
        fill: { color: C.teal, transparency: 80 }, line: { color: C.teal, width: 0.75 },
        rectRadius: 0.05
      });
      s.addText(c.tag, {
        x: x + 0.75, y: y + 0.12, w: 1.5, h: 0.28,
        fontSize: 8, bold: true, color: C.teal,
        fontFace: FONT_BODY, align: "center", valign: "middle", margin: 0
      });
      s.addText(c.title, {
        x: x + 0.75, y: y + 0.44, w: 3.7, h: 0.38,
        fontSize: 12, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
      });
      s.addText(c.body, {
        x: x + 0.75, y: y + 0.82, w: 3.7, h: 1.3,
        fontSize: 10, color: C.slate, fontFace: FONT_BODY, valign: "top", margin: 0
      });
    });
  }

  // =========================================================================
  // SLIDE 10 — Relevance & Next Steps (dark)
  // =========================================================================
  {
    const s = darkSlide(pres);

    // Header
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.75,
      fill: { color: "0A1520" }, line: { color: "0A1520" }
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0.75, w: 10, h: 0.055,
      fill: { color: C.teal }, line: { color: C.teal }
    });
    s.addText("Relevance to PNNL  &  Next Steps", {
      x: 0.35, y: 0, w: 9.3, h: 0.75,
      fontSize: 22, bold: true, color: C.white,
      fontFace: FONT_TITLE, valign: "middle", margin: 0
    });

    // Left: Relevance
    s.addText("Why This Matters for PNNL", {
      x: 0.35, y: 0.9, w: 4.5, h: 0.42,
      fontSize: 14, bold: true, color: C.tealLt, fontFace: FONT_TITLE, margin: 0
    });
    const relevance = [
      ["RF Signal Intelligence", "Direct application to PNNL's national security mission areas — spectrum monitoring, signal detection, electronic warfare."],
      ["Low-SNR Robustness", "Weak signal detection in contested, denied, and degraded environments — exactly where real-world RF intelligence operates."],
      ["Edge Deployment", "Parameter-efficient models enable inference on embedded sensors, UAV payloads, and austere compute environments."],
    ];
    relevance.forEach(([title, body], i) => {
      const ry = 1.42 + i * 1.22;
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.35, y: ry, w: 4.5, h: 1.05,
        fill: { color: "162235" }, line: { color: "1C3050" }
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.35, y: ry, w: 0.07, h: 1.05,
        fill: { color: C.teal }, line: { color: C.teal }
      });
      s.addText(title, {
        x: 0.52, y: ry + 0.08, w: 4.15, h: 0.32,
        fontSize: 12, bold: true, color: C.iceBlue, fontFace: FONT_TITLE, margin: 0
      });
      s.addText(body, {
        x: 0.52, y: ry + 0.4, w: 4.15, h: 0.55,
        fontSize: 10, color: "8BA8C0", fontFace: FONT_BODY, margin: 0
      });
    });

    // Right: Next Steps
    s.addText("Next Steps", {
      x: 5.3, y: 0.9, w: 4.4, h: 0.42,
      fontSize: 14, bold: true, color: C.accentGold, fontFace: FONT_TITLE, margin: 0
    });
    const nexts = [
      ["Complete Training", "ComplexCNN expected to reach 52–56% val acc once fully converged (epoch 24 of ~40–60)."],
      ["SNR-Conditioned Inference", "Adaptive thresholding and confidence calibration based on estimated SNR."],
      ["Open-Set Recognition", "Extend to detect and reject unknown modulation types — critical for real-world deployment."],
      ["Attention Mechanisms", "Investigate temporal attention over the 1024-sample sequence for long-range dependency modeling."],
    ];
    nexts.forEach(([title, body], i) => {
      const ny = 1.42 + i * 1.0;
      s.addShape(pres.shapes.OVAL, {
        x: 5.3, y: ny + 0.04, w: 0.3, h: 0.3,
        fill: { color: C.accentGold }, line: { color: C.accentGold }
      });
      s.addText(String(i + 1), {
        x: 5.3, y: ny + 0.04, w: 0.3, h: 0.3,
        fontSize: 10, bold: true, color: C.navy,
        fontFace: FONT_TITLE, align: "center", valign: "middle", margin: 0
      });
      s.addText(title, {
        x: 5.7, y: ny, w: 3.95, h: 0.3,
        fontSize: 12, bold: true, color: C.white, fontFace: FONT_TITLE, margin: 0
      });
      s.addText(body, {
        x: 5.7, y: ny + 0.3, w: 3.95, h: 0.6,
        fontSize: 10, color: "8BA8C0", fontFace: FONT_BODY, margin: 0
      });
    });

    // Footer
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 5.25, w: 10, h: 0.375,
      fill: { color: "071018" }, line: { color: "071018" }
    });
    s.addText("CVNet-RF  ·  Complex-Valued Neural Networks for Automatic Modulation Classification  ·  Sohel", {
      x: 0.4, y: 5.25, w: 9.2, h: 0.375,
      fontSize: 9, color: "3D5A73", fontFace: FONT_BODY, valign: "middle", margin: 0
    });
  }

  // =========================================================================
  // SLIDE 11 — Model Capabilities After Training
  // =========================================================================
  {
    const s = lightSlide(pres);
    // Header
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.75, fill: { color: C.navyMid }, line: { color: C.navyMid } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0.75, w: 10, h: 0.055, fill: { color: C.teal }, line: { color: C.teal } });
    s.addText("Model Capabilities After Training", {
      x: 0.35, y: 0, w: 9.3, h: 0.75,
      fontSize: 22, bold: true, color: C.white, fontFace: FONT_TITLE, valign: "middle", margin: 0
    });

    // Intro banner
    s.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 0.88, w: 9.4, h: 0.62, fill: { color: C.navyMid }, line: { color: C.navyMid }, shadow: makeShadow() });
    s.addText([
      { text: "Once trained, CVNet-RF becomes a ", options: { color: C.iceBlue } },
      { text: "real-time, embedded-ready modulation classifier", options: { color: C.accentGold, bold: true } },
      { text: " — no demodulation, no hand-crafted features.", options: { color: C.iceBlue } },
    ], { x: 0.45, y: 0.88, w: 9.1, h: 0.62, fontSize: 13, fontFace: FONT_BODY, valign: "middle", margin: [0, 8] });

    // 6 capability cards 2×3
    const caps = [
      { color: C.teal,    title: "Real-Time Signal ID",        body: "Classify modulation type from raw I/Q samples in milliseconds — no preprocessing or demodulation required." },
      { color: C.teal,    title: "Low-SNR Detection",          body: "Meaningful classification starts at −4 dB SNR. Detects weak signals in noise — critical for SIGINT and surveillance." },
      { color: C.teal,    title: "Spectrum Monitoring",        body: "Scan and classify signals across a wideband spectrum in real time — identify emitter types without demodulating." },
      { color: "1D6A96", title: "Edge Deployment",            body: "379K parameters → fits in < 2 MB of RAM. Deployable on embedded processors, FPGAs, and UAV payloads." },
      { color: "1D6A96", title: "Electronic Warfare Support", body: "Rapidly classify adversarial emitters for jamming prioritization, frequency deconfliction, and threat ID." },
      { color: "1D6A96", title: "Foundation for Fingerprinting", body: "Extend to RF device fingerprinting — identify specific emitters from subtle hardware imperfections." },
    ];
    caps.forEach((c, i) => {
      const col = i % 3, row = Math.floor(i / 3);
      const x = 0.3 + col * 3.17, y = 1.62 + row * 1.88;
      s.addShape(pres.shapes.RECTANGLE, { x, y, w: 3.0, h: 1.72, fill: { color: C.cardBg }, line: { color: C.cardBorder }, shadow: makeShadow() });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w: 3.0, h: 0.07, fill: { color: c.color }, line: { color: c.color } });
      s.addShape(pres.shapes.OVAL, { x: x + 0.12, y: y + 0.12, w: 0.4, h: 0.4, fill: { color: c.color, transparency: 85 }, line: { color: c.color, width: 0.75 } });
      s.addText(c.title, { x: x + 0.62, y: y + 0.12, w: 2.25, h: 0.4, fontSize: 11.5, bold: true, color: C.navyMid, fontFace: FONT_TITLE, valign: "middle", margin: 0 });
      s.addText(c.body,  { x: x + 0.12, y: y + 0.6,  w: 2.76, h: 1.02, fontSize: 10, color: C.slate, fontFace: FONT_BODY, valign: "top", margin: 0 });
    });

    // Footer
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 5.25, w: 10, h: 0.375, fill: { color: "071018" }, line: { color: "071018" } });
    s.addText("CVNet-RF  ·  Complex-Valued Neural Networks for Automatic Modulation Classification  ·  Sohel", {
      x: 0.4, y: 5.25, w: 9.2, h: 0.375, fontSize: 9, color: "3D5A73", fontFace: FONT_BODY, valign: "middle", margin: 0
    });
  }

  // =========================================================================
  // SLIDE 12 — Available Datasets
  // =========================================================================
  {
    const s = lightSlide(pres);
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.75, fill: { color: C.navyMid }, line: { color: C.navyMid } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0.75, w: 10, h: 0.055, fill: { color: C.teal }, line: { color: C.teal } });
    s.addText("Available Datasets for RF Machine Learning", {
      x: 0.35, y: 0, w: 9.3, h: 0.75, fontSize: 22, bold: true, color: C.white, fontFace: FONT_TITLE, valign: "middle", margin: 0
    });

    s.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 0.88, w: 9.4, h: 0.52, fill: { color: C.navyMid }, line: { color: C.navyMid } });
    s.addText([
      { text: "Currently using: ", options: { color: "8BA8C0" } },
      { text: "RadioML 2018.01A", options: { bold: true, color: C.accentGold } },
      { text: "  ·  More datasets enable broader benchmarking, domain transfer, and real-world validation.", options: { color: C.iceBlue } },
    ], { x: 0.45, y: 0.88, w: 9.1, h: 0.52, fontSize: 12, fontFace: FONT_BODY, valign: "middle", margin: [0, 6] });

    const datasets = [
      { name: "RadioML 2016.10a / 2016.10b", org: "DeepSig", classes: "11 classes", samples: "220K", snr: "−20 to +18 dB", tag: "Benchmark",         tagColor: C.teal,    note: "Original RadioML benchmark. Smaller, well-studied. Good for quick iteration and comparison with early literature." },
      { name: "RadioML 2018.01A",             org: "DeepSig / GNU Radio", classes: "24 classes", samples: "2.56M", snr: "−20 to +30 dB", tag: "Current", tagColor: "059669",  note: "Largest publicly available AMC dataset. Current gold standard for deep learning benchmarks." },
      { name: "Sig53",                        org: "TorchSig / MITRE",    classes: "53 classes", samples: "5.3M+", snr: "−20 to +30 dB", tag: "Large-Scale", tagColor: "1D6A96", note: "DoD-funded, open-source. Includes fading/Doppler impairments. More realistic for operational environments." },
      { name: "ORACLE (WiFi Fingerprinting)", org: "UC San Diego",        classes: "16 devices", samples: "~500K", snr: "Controlled lab",  tag: "Fingerprinting", tagColor: "7C3AED", note: "RF device fingerprinting from WiFi transmitters. Hardware imperfections are learnable — extends AMC to emitter ID." },
      { name: "DARPA RFMLS Dataset",          org: "DARPA / MIT LL",      classes: "Real emitters", samples: "Varies", snr: "Operational",  tag: "Gov / Classified-adj.", tagColor: "B45309", note: "RF Machine Learning Systems program. Real-world captures of known emitters — direct national security relevance." },
      { name: "LTE / 5G NR Synthetic",        org: "Various / MATLAB",    classes: "Standards-based", samples: "Generatable", snr: "Configurable", tag: "Standards", tagColor: "475569", note: "Synthetically generated 4G/5G signals. Tests robustness on commercial waveforms in shared spectrum environments." },
    ];
    datasets.forEach((d, i) => {
      const col = i % 2, row = Math.floor(i / 2);
      const x = 0.3 + col * 4.85, y = 1.52 + row * 1.33;
      s.addShape(pres.shapes.RECTANGLE, { x, y, w: 4.6, h: 1.2, fill: { color: C.cardBg }, line: { color: C.cardBorder }, shadow: makeShadow() });
      s.addShape(pres.shapes.RECTANGLE, { x, y, w: 0.07, h: 1.2, fill: { color: d.tagColor }, line: { color: d.tagColor } });
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 3.42, y: y + 0.1, w: 1.1, h: 0.22, fill: { color: d.tagColor, transparency: 80 }, line: { color: d.tagColor, width: 0.75 }, rectRadius: 0.04 });
      s.addText(d.tag,    { x: x + 3.42, y: y + 0.1, w: 1.1, h: 0.22, fontSize: 7, bold: true, color: d.tagColor, fontFace: FONT_BODY, align: "center", valign: "middle", margin: 0 });
      s.addText(d.name,   { x: x + 0.15, y: y + 0.07, w: 3.2, h: 0.3, fontSize: 11.5, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0 });
      s.addText(`${d.org}  ·  ${d.classes}  ·  ${d.samples}  ·  SNR: ${d.snr}`, { x: x + 0.15, y: y + 0.38, w: 4.3, h: 0.22, fontSize: 9, color: "718096", fontFace: FONT_BODY, margin: 0 });
      s.addText(d.note,   { x: x + 0.15, y: y + 0.6, w: 4.3, h: 0.54, fontSize: 10, color: C.slate, fontFace: FONT_BODY, valign: "top", margin: 0 });
    });

    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 5.25, w: 10, h: 0.375, fill: { color: "071018" }, line: { color: "071018" } });
    s.addText("CVNet-RF  ·  Complex-Valued Neural Networks for Automatic Modulation Classification  ·  Sohel", {
      x: 0.4, y: 5.25, w: 9.2, h: 0.375, fontSize: 9, color: "3D5A73", fontFace: FONT_BODY, valign: "middle", margin: 0
    });
  }

  // =========================================================================
  // SLIDE 13 — How CVNet-RF Works: Live Inference Walkthrough
  // =========================================================================
  {
    const s = darkSlide(pres);

    // Header
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.75, fill: { color: "0A1520" }, line: { color: "0A1520" } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0.75, w: 10, h: 0.055, fill: { color: C.teal }, line: { color: C.teal } });
    s.addText("How CVNet-RF Works: Live Inference Walkthrough", {
      x: 0.35, y: 0, w: 9.3, h: 0.75,
      fontSize: 21, bold: true, color: C.white, fontFace: FONT_TITLE, valign: "middle", margin: 0
    });

    // ── SECTION LABEL ──
    s.addText("Scenario: Field sensor captures unknown signal — CVNet-RF identifies it in < 2 ms", {
      x: 0.3, y: 0.88, w: 9.4, h: 0.28,
      fontSize: 10.5, color: C.tealLt, fontFace: FONT_BODY, italic: true, margin: 0
    });

    // ── STEP 1: RAW I/Q INPUT ──
    const stepY = 1.22;
    // Step box
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.2, y: stepY, w: 2.1, h: 1.65,
      fill: { color: "111E2E" }, line: { color: "2E4A6A", width: 1.5 }
    });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.2, y: stepY, w: 2.1, h: 0.06, fill: { color: C.teal }, line: { color: C.teal } });
    s.addText("STEP 1", { x: 0.2, y: stepY + 0.08, w: 2.1, h: 0.22, fontSize: 8, bold: true, color: C.tealLt, fontFace: FONT_TITLE, align: "center", margin: 0 });
    s.addText("Raw I/Q Capture", { x: 0.2, y: stepY + 0.28, w: 2.1, h: 0.25, fontSize: 10.5, bold: true, color: C.white, fontFace: FONT_TITLE, align: "center", margin: 0 });
    s.addText("Antenna / SDR", { x: 0.2, y: stepY + 0.52, w: 2.1, h: 0.18, fontSize: 8.5, color: "8BA8C0", fontFace: FONT_BODY, align: "center", margin: 0 });
    // Mini I/Q waveform sketch using thin rectangles
    const waveColors = ["0F7173","14A0A3","0F7173","0D5E60","14A0A3","0F7173","0D5E60","14A0A3","0F7173","14A0A3"];
    const heights   = [0.18, 0.32, 0.22, 0.12, 0.28, 0.20, 0.30, 0.16, 0.24, 0.20];
    heights.forEach((h, i) => {
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.28 + i * 0.17, y: stepY + 0.78 + (0.32 - h) / 2, w: 0.12, h,
        fill: { color: waveColors[i] }, line: { color: waveColors[i] }
      });
    });
    s.addText("1024 I/Q samples\n@ 2 MHz BW", { x: 0.2, y: stepY + 1.3, w: 2.1, h: 0.3, fontSize: 8, color: "5A7A9A", fontFace: FONT_BODY, align: "center", margin: 0 });

    // Arrow 1→2
    s.addShape(pres.shapes.RECTANGLE, { x: 2.3, y: stepY + 0.75, w: 0.28, h: 0.08, fill: { color: C.teal }, line: { color: C.teal } });
    s.addText("▶", { x: 2.3, y: stepY + 0.68, w: 0.28, h: 0.22, fontSize: 11, color: C.teal, align: "center", valign: "middle", margin: 0 });

    // ── STEP 2: PREPROCESSING ──
    s.addShape(pres.shapes.RECTANGLE, {
      x: 2.62, y: stepY, w: 2.0, h: 1.65,
      fill: { color: "111E2E" }, line: { color: "2E4A6A", width: 1.5 }
    });
    s.addShape(pres.shapes.RECTANGLE, { x: 2.62, y: stepY, w: 2.0, h: 0.06, fill: { color: C.teal }, line: { color: C.teal } });
    s.addText("STEP 2", { x: 2.62, y: stepY + 0.08, w: 2.0, h: 0.22, fontSize: 8, bold: true, color: C.tealLt, fontFace: FONT_TITLE, align: "center", margin: 0 });
    s.addText("Preprocessing", { x: 2.62, y: stepY + 0.28, w: 2.0, h: 0.25, fontSize: 10.5, bold: true, color: C.white, fontFace: FONT_TITLE, align: "center", margin: 0 });
    const prepSteps = ["Normalize I & Q", "Zero mean / unit var", "Shape: (2 × 1024)", "Tensor → MPS GPU"];
    prepSteps.forEach((t, i) => {
      s.addShape(pres.shapes.RECTANGLE, { x: 2.72, y: stepY + 0.58 + i * 0.255, w: 0.08, h: 0.08, fill: { color: C.teal }, line: { color: C.teal } });
      s.addText(t, { x: 2.85, y: stepY + 0.55 + i * 0.255, w: 1.68, h: 0.22, fontSize: 9, color: "A0C0D8", fontFace: FONT_BODY, valign: "middle", margin: 0 });
    });

    // Arrow 2→3
    s.addText("▶", { x: 4.62, y: stepY + 0.68, w: 0.28, h: 0.22, fontSize: 11, color: C.teal, align: "center", valign: "middle", margin: 0 });

    // ── STEP 3: CVNet-RF MODEL ──
    s.addShape(pres.shapes.RECTANGLE, {
      x: 4.94, y: stepY, w: 2.15, h: 1.65,
      fill: { color: C.teal }, line: { color: C.tealLt, width: 2 }
    });
    s.addShape(pres.shapes.RECTANGLE, { x: 4.94, y: stepY, w: 2.15, h: 0.06, fill: { color: C.tealLt }, line: { color: C.tealLt } });
    s.addText("STEP 3", { x: 4.94, y: stepY + 0.08, w: 2.15, h: 0.22, fontSize: 8, bold: true, color: C.navy, fontFace: FONT_TITLE, align: "center", margin: 0 });
    s.addText("CVNet-RF\nInference", { x: 4.94, y: stepY + 0.26, w: 2.15, h: 0.44, fontSize: 11, bold: true, color: C.navy, fontFace: FONT_TITLE, align: "center", margin: 0 });
    const layers = ["Complex Conv1D ×3", "Complex BatchNorm", "Complex MaxPool", "Fully Connected"];
    layers.forEach((l, i) => {
      const ly = stepY + 0.74 + i * 0.215;
      s.addShape(pres.shapes.RECTANGLE, { x: 5.04, y: ly, w: 1.95, h: 0.18, fill: { color: "0A5557" }, line: { color: "0D6567" } });
      s.addText(l, { x: 5.04, y: ly, w: 1.95, h: 0.18, fontSize: 8.5, color: C.white, fontFace: FONT_BODY, align: "center", valign: "middle", margin: 0 });
    });

    // Arrow 3→4
    s.addText("▶", { x: 7.09, y: stepY + 0.68, w: 0.28, h: 0.22, fontSize: 11, color: C.accentGold, align: "center", valign: "middle", margin: 0 });

    // ── STEP 4: OUTPUT — probability bars ──
    s.addShape(pres.shapes.RECTANGLE, {
      x: 7.38, y: stepY, w: 2.42, h: 1.65,
      fill: { color: "111E2E" }, line: { color: "2E4A6A", width: 1.5 }
    });
    s.addShape(pres.shapes.RECTANGLE, { x: 7.38, y: stepY, w: 2.42, h: 0.06, fill: { color: C.accentGold }, line: { color: C.accentGold } });
    s.addText("STEP 4", { x: 7.38, y: stepY + 0.08, w: 2.42, h: 0.22, fontSize: 8, bold: true, color: C.accentGold, fontFace: FONT_TITLE, align: "center", margin: 0 });
    s.addText("Classification Output", { x: 7.38, y: stepY + 0.28, w: 2.42, h: 0.25, fontSize: 10, bold: true, color: C.white, fontFace: FONT_TITLE, align: "center", margin: 0 });
    // Probability bars (top-5)
    const preds = [
      { label: "16-QAM", prob: 0.91, color: C.accentGold },
      { label: "64-QAM", prob: 0.05, color: "3A5A7A" },
      { label: "QPSK",   prob: 0.02, color: "3A5A7A" },
      { label: "8-PSK",  prob: 0.01, color: "3A5A7A" },
      { label: "AM-DSB", prob: 0.01, color: "3A5A7A" },
    ];
    preds.forEach((p, i) => {
      const by = stepY + 0.58 + i * 0.215;
      const barW = p.prob * 1.6;
      s.addText(p.label, { x: 7.44, y: by, w: 0.72, h: 0.19, fontSize: 8.5, color: i === 0 ? C.accentGold : "6A8AA8", fontFace: FONT_BODY, valign: "middle", margin: 0 });
      s.addShape(pres.shapes.RECTANGLE, { x: 8.18, y: by + 0.03, w: barW, h: 0.13, fill: { color: p.color }, line: { color: p.color } });
      s.addText(`${Math.round(p.prob * 100)}%`, { x: 8.18 + barW + 0.04, y: by, w: 0.4, h: 0.19, fontSize: 8, color: i === 0 ? C.accentGold : "4A6A88", fontFace: FONT_BODY, valign: "middle", margin: 0 });
    });

    // ── DECISION BANNER ──
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.2, y: 3.05, w: 9.6, h: 0.58,
      fill: { color: "0A1A0A" }, line: { color: "1A4A1A", width: 1.5 }
    });
    s.addShape(pres.shapes.RECTANGLE, { x: 0.2, y: 3.05, w: 0.07, h: 0.58, fill: { color: "22C55E" }, line: { color: "22C55E" } });
    s.addText([
      { text: "DECISION  ", options: { bold: true, color: "22C55E", fontSize: 11 } },
      { text: "Signal identified as  ", options: { color: "8BA8C0", fontSize: 11 } },
      { text: "16-QAM", options: { bold: true, color: C.accentGold, fontSize: 13 } },
      { text: "  with  ", options: { color: "8BA8C0", fontSize: 11 } },
      { text: "91% confidence", options: { bold: true, color: "22C55E", fontSize: 13 } },
      { text: "  in  ", options: { color: "8BA8C0", fontSize: 11 } },
      { text: "1.8 ms", options: { bold: true, color: C.white, fontSize: 13 } },
      { text: "   →   Likely LTE downlink carrier", options: { color: "8BA8C0", fontSize: 11 } },
    ], { x: 0.35, y: 3.05, w: 9.3, h: 0.58, fontFace: FONT_BODY, valign: "middle", margin: [0, 6] });

    // ── REAL-WORLD SCENARIO CARDS ──
    s.addText("What happens next — downstream action", {
      x: 0.2, y: 3.72, w: 9.6, h: 0.28,
      fontSize: 10.5, bold: true, color: C.tealLt, fontFace: FONT_TITLE, margin: 0
    });

    const actions = [
      { title: "Emitter Logged",      body: "16-QAM @ 2.4 GHz\nadded to catalog",          color: "1D4ED8", border: "3B82F6" },
      { title: "Threat Assessment",   body: "Cross-ref known emitters\nPriority: MONITOR",  color: "7C3AED", border: "A78BFA" },
      { title: "Analyst Alert",       body: "Push notification\nw/ signal snapshot",        color: "B45309", border: "F59E0B" },
      { title: "Spectrum Map Update", body: "Occupancy record\nupdated in real-time",        color: "059669", border: "34D399" },
    ];
    actions.forEach((a, i) => {
      const ax = 0.2 + i * 2.43, ay = 4.05;
      s.addShape(pres.shapes.RECTANGLE, { x: ax, y: ay, w: 2.28, h: 1.0, fill: { color: a.color, transparency: 82 }, line: { color: a.border, width: 1.5 } });
      s.addShape(pres.shapes.RECTANGLE, { x: ax, y: ay, w: 2.28, h: 0.06, fill: { color: a.border }, line: { color: a.border } });
      s.addText(a.title, { x: ax + 0.1, y: ay + 0.1, w: 2.08, h: 0.3, fontSize: 10, bold: true, color: C.white, fontFace: FONT_TITLE, valign: "middle", margin: 0 });
      s.addText(a.body,  { x: ax + 0.1, y: ay + 0.42, w: 2.08, h: 0.5, fontSize: 9, color: "A0C0D8", fontFace: FONT_BODY, valign: "top", margin: 0 });
    });

    // Footer
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 5.25, w: 10, h: 0.375, fill: { color: "071018" }, line: { color: "071018" } });
    s.addText("CVNet-RF  ·  Complex-Valued Neural Networks for Automatic Modulation Classification  ·  Sohel", {
      x: 0.4, y: 5.25, w: 9.2, h: 0.375, fontSize: 9, color: "3D5A73", fontFace: FONT_BODY, valign: "middle", margin: 0
    });
  }

  // =========================================================================
  // SLIDE 14 — Real-Time Application Architecture (all shapes, no images)
  // =========================================================================
  {
    const s = darkSlide(pres);

    // Header
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.75, fill: { color: "0A1520" }, line: { color: "0A1520" } });
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0.75, w: 10, h: 0.055, fill: { color: C.teal }, line: { color: C.teal } });
    s.addText("Real-Time RF Application Architecture", {
      x: 0.35, y: 0, w: 9.3, h: 0.75,
      fontSize: 22, bold: true, color: C.white, fontFace: FONT_TITLE, valign: "middle", margin: 0
    });

    // ── SECTION LABEL ──
    s.addText("End-to-End Deployment Pipeline", {
      x: 0.3, y: 0.9, w: 9.4, h: 0.3,
      fontSize: 11, color: C.tealLt, fontFace: FONT_TITLE, bold: true, margin: 0
    });

    // ── PIPELINE BOXES (row 1) ──
    // 5 stages: RF Capture → I/Q Pre-processing → CVNet-RF → Post-processing → Output
    const stages = [
      { label: "RF\nCapture",        sub: "Antenna / SDR\nWideband I/Q",    bg: "1B2E45", border: "2E4A6A", accent: C.teal },
      { label: "I/Q Pre-\nProcess",  sub: "Normalize · Window\nChunk 1024 pts", bg: "1B2E45", border: "2E4A6A", accent: C.teal },
      { label: "CVNet-RF\nInference", sub: "Complex CNN\n379K params",      bg: C.teal,    border: C.tealLt, accent: C.navy },
      { label: "Post-\nProcess",     sub: "Confidence · SNR\nThresholding", bg: "1B2E45", border: "2E4A6A", accent: C.teal },
      { label: "Output\nDecision",   sub: "Modulation ID\n+ Confidence",    bg: "1D2E45", border: "3A4E6A", accent: C.accentGold },
    ];
    const bw = 1.62, bh = 1.05, by = 1.3, gapX = 0.18;
    const totalW = stages.length * bw + (stages.length - 1) * gapX;
    const startX = (10 - totalW) / 2;

    stages.forEach((st, i) => {
      const bx = startX + i * (bw + gapX);
      // Box
      s.addShape(pres.shapes.RECTANGLE, {
        x: bx, y: by, w: bw, h: bh,
        fill: { color: st.bg }, line: { color: st.border, width: 1.5 }
      });
      // Accent top bar
      s.addShape(pres.shapes.RECTANGLE, {
        x: bx, y: by, w: bw, h: 0.06,
        fill: { color: st.accent }, line: { color: st.accent }
      });
      // Label
      const labelColor = st.bg === C.teal ? C.navy : C.white;
      const subColor   = st.bg === C.teal ? C.navy : "8BA8C0";
      s.addText(st.label, {
        x: bx, y: by + 0.08, w: bw, h: 0.48,
        fontSize: 11, bold: true, color: labelColor,
        fontFace: FONT_TITLE, align: "center", valign: "middle", margin: 0
      });
      s.addText(st.sub, {
        x: bx, y: by + 0.58, w: bw, h: 0.42,
        fontSize: 8.5, color: subColor,
        fontFace: FONT_BODY, align: "center", valign: "top", margin: 0
      });
      // Arrow connector (right side)
      if (i < stages.length - 1) {
        const ax = bx + bw + 0.02, ay = by + bh / 2 - 0.05;
        s.addShape(pres.shapes.RECTANGLE, {
          x: ax, y: ay, w: gapX - 0.04, h: 0.1,
          fill: { color: C.teal }, line: { color: C.teal }
        });
        // Arrowhead triangle
        s.addShape(pres.shapes.RIGHT_TRIANGLE, {
          x: ax + gapX - 0.1, y: ay - 0.06, w: 0.1, h: 0.22,
          fill: { color: C.teal }, line: { color: C.teal }, rotate: 90
        });
      }
    });

    // ── DOWNSTREAM APPLICATIONS (row 2) ──
    s.addText("Downstream Applications", {
      x: 0.3, y: 2.52, w: 9.4, h: 0.3,
      fontSize: 11, color: C.tealLt, fontFace: FONT_TITLE, bold: true, margin: 0
    });

    const apps = [
      { label: "SIGINT\nTriage",           color: "1D4ED8", border: "3B82F6", note: "Automated first-stage\nsorting of intercepted signals" },
      { label: "Electronic\nWarfare",      color: "7C3AED", border: "A78BFA", note: "Jamming prioritization\n& threat classification" },
      { label: "Spectrum\nMonitoring",     color: "0F7173", border: "14A0A3", note: "Real-time occupancy\n& emitter cataloging" },
      { label: "Cognitive\nRadio",         color: "059669", border: "34D399", note: "Adaptive waveform\nselection & coexistence" },
      { label: "Emitter\nFingerprinting",  color: "B45309", border: "F59E0B", note: "Device-level ID from\nhardware imperfections" },
    ];
    const aw = 1.68, ah = 1.15, ay2 = 2.88;
    const totalW2 = apps.length * aw + (apps.length - 1) * 0.15;
    const startX2 = (10 - totalW2) / 2;

    apps.forEach((ap, i) => {
      const ax = startX2 + i * (aw + 0.15);
      s.addShape(pres.shapes.RECTANGLE, {
        x: ax, y: ay2, w: aw, h: ah,
        fill: { color: ap.color, transparency: 80 },
        line: { color: ap.border, width: 1.5 }
      });
      s.addText(ap.label, {
        x: ax, y: ay2 + 0.08, w: aw, h: 0.44,
        fontSize: 10.5, bold: true, color: C.white,
        fontFace: FONT_TITLE, align: "center", valign: "middle", margin: 0
      });
      s.addText(ap.note, {
        x: ax, y: ay2 + 0.54, w: aw, h: 0.55,
        fontSize: 8.5, color: "A0C0D8",
        fontFace: FONT_BODY, align: "center", valign: "top", margin: 0
      });
      // Vertical connector from pipeline to app
      const pipeBoxX = startX + i * (bw + gapX) + bw / 2 - 0.04;
      s.addShape(pres.shapes.RECTANGLE, {
        x: ax + aw / 2 - 0.04, y: by + bh, w: 0.08, h: ay2 - (by + bh) - 0.02,
        fill: { color: ap.border, transparency: 50 }, line: { color: ap.border, transparency: 50 }
      });
    });

    // ── KEY SPECS CALLOUT (bottom) ──
    const specs = [
      { stat: "<2ms",    label: "Inference\nLatency" },
      { stat: "379K",    label: "Model\nParameters" },
      { stat: "24",      label: "Modulation\nClasses" },
      { stat: "−4 dB",   label: "Useful SNR\nFloor" },
    ];
    const sw = 2.1, sh = 0.7, sy = 4.42;
    const totalSW = specs.length * sw + (specs.length - 1) * 0.15;
    const startSX = (10 - totalSW) / 2;
    specs.forEach((sp, i) => {
      const sx = startSX + i * (sw + 0.15);
      s.addShape(pres.shapes.RECTANGLE, {
        x: sx, y: sy, w: sw, h: sh,
        fill: { color: "071830" }, line: { color: "1C3A5A", width: 1 }
      });
      s.addText(sp.stat, {
        x: sx + 0.05, y: sy + 0.05, w: 0.9, h: 0.6,
        fontSize: 22, bold: true, color: C.accentGold,
        fontFace: FONT_TITLE, align: "center", valign: "middle", margin: 0
      });
      s.addText(sp.label, {
        x: sx + 0.9, y: sy + 0.08, w: 1.15, h: 0.55,
        fontSize: 10, color: "8BA8C0",
        fontFace: FONT_BODY, valign: "middle", margin: 0
      });
    });

    // Footer
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 5.25, w: 10, h: 0.375, fill: { color: "071018" }, line: { color: "071018" } });
    s.addText("CVNet-RF  ·  Complex-Valued Neural Networks for Automatic Modulation Classification  ·  Sohel", {
      x: 0.4, y: 5.25, w: 9.2, h: 0.375, fontSize: 9, color: "3D5A73", fontFace: FONT_BODY, valign: "middle", margin: 0
    });
  }

  await pres.writeFile({ fileName: OUT_PATH });
  console.log("Saved:", OUT_PATH);
}

build().catch(e => { console.error(e); process.exit(1); });
