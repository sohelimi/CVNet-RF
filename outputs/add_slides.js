"use strict";
/**
 * Appends 3 new slides to CVNet-RF_Portfolio.pptx:
 *   Slide 11 — Model Capabilities After Training
 *   Slide 12 — Available Datasets Beyond RadioML 2018.01A
 *   Slide 13 — Raw Data Infographics & PNNL Use-Case Flow
 */
const pptxgen = require("pptxgenjs");
const fs = require("fs");

const C = {
  navy:       "0D1B2A",
  navyMid:    "1B2E45",
  teal:       "0F7173",
  tealLt:     "14A0A3",
  iceBlue:    "CADCFC",
  white:      "FFFFFF",
  offWhite:   "F4F7FC",
  slate:      "4A5568",
  slateLight: "718096",
  cardBg:     "FFFFFF",
  cardBorder: "E2E8F0",
  accentGold: "F59E0B",
  green:      "059669",
  greenLt:    "D1FAE5",
};
const FONT_TITLE = "Calibri";
const FONT_BODY  = "Calibri";
const path       = require("path");
const PLOT_DIR   = path.join(__dirname, "plots");
const OUT_PATH   = path.join(__dirname, "CVNet-RF_Portfolio.pptx");

const makeShadow = () => ({ type: "outer", color: "000000", blur: 8, offset: 3, angle: 135, opacity: 0.12 });

function lightSlide(pres) {
  const s = pres.addSlide();
  s.background = { color: C.offWhite };
  return s;
}
function darkSlide(pres) {
  const s = pres.addSlide();
  s.background = { color: C.navy };
  return s;
}
function addHeader(slide, title, pres) {
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 10, h: 0.75,
    fill: { color: C.navyMid }, line: { color: C.navyMid }
  });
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

async function build() {
  // We create a NEW pptxgen instance and load the existing file
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9";

  // PptxGenJS doesn't support loading existing files — we add slides
  // then use python-pptx to merge. Instead, regenerate all slides by
  // importing the original script and appending here.
  // ——— simpler: just produce a 3-slide "addendum" pptx, then merge in Python ———

  // =========================================================================
  // SLIDE 11 — Model Capabilities After Training
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "Model Capabilities After Training", pres);

    // Intro sentence
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.3, y: 0.88, w: 9.4, h: 0.62,
      fill: { color: C.navyMid }, line: { color: C.navyMid },
      shadow: makeShadow()
    });
    s.addText([
      { text: "Once trained, CVNet-RF becomes a ", options: { color: C.iceBlue } },
      { text: "real-time, embedded-ready modulation classifier", options: { color: C.accentGold, bold: true } },
      { text: " — no demodulation, no hand-crafted features.", options: { color: C.iceBlue } },
    ], {
      x: 0.45, y: 0.88, w: 9.1, h: 0.62,
      fontSize: 13, fontFace: FONT_BODY, valign: "middle", margin: [0, 8]
    });

    // 6 capability cards in 2 rows × 3 cols
    const caps = [
      {
        icon: "📡", color: C.teal,
        title: "Real-Time Signal ID",
        body: "Classify modulation type from raw I/Q samples in milliseconds — no preprocessing or demodulation required."
      },
      {
        icon: "🔍", color: C.teal,
        title: "Low-SNR Detection",
        body: "Meaningful classification starts at −4 dB SNR. Detects weak signals in noise — critical for SIGINT and surveillance."
      },
      {
        icon: "📊", color: C.teal,
        title: "Spectrum Monitoring",
        body: "Scan and classify signals across a wideband spectrum in real time — identify emitter types without demodulating."
      },
      {
        icon: "⚡", color: "1D6A96",
        title: "Edge Deployment",
        body: "379K parameters → fits in < 2 MB of RAM. Deployable on embedded processors, FPGAs, and UAV payloads."
      },
      {
        icon: "🛡", color: "1D6A96",
        title: "Electronic Warfare Support",
        body: "Rapidly classify adversarial emitters for jamming prioritization, frequency deconfliction, and threat ID."
      },
      {
        icon: "🔬", color: "1D6A96",
        title: "Foundation for Fingerprinting",
        body: "Extend to RF device fingerprinting — identify specific emitters (not just modulation type) from subtle hardware imperfections."
      },
    ];

    caps.forEach((c, i) => {
      const col = i % 3, row = Math.floor(i / 3);
      const x = 0.3 + col * 3.17;
      const y = 1.62 + row * 1.9;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 3.0, h: 1.75,
        fill: { color: C.cardBg }, line: { color: C.cardBorder },
        shadow: makeShadow()
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 3.0, h: 0.07,
        fill: { color: c.color }, line: { color: c.color }
      });
      // Icon circle
      s.addShape(pres.shapes.OVAL, {
        x: x + 0.12, y: y + 0.12, w: 0.42, h: 0.42,
        fill: { color: c.color, transparency: 85 }, line: { color: c.color, width: 0.75 }
      });
      s.addText(c.icon, {
        x: x + 0.12, y: y + 0.12, w: 0.42, h: 0.42,
        fontSize: 14, align: "center", valign: "middle", margin: 0
      });
      s.addText(c.title, {
        x: x + 0.62, y: y + 0.14, w: 2.25, h: 0.38,
        fontSize: 11.5, bold: true, color: C.navyMid,
        fontFace: FONT_TITLE, valign: "middle", margin: 0
      });
      s.addText(c.body, {
        x: x + 0.12, y: y + 0.6, w: 2.76, h: 1.05,
        fontSize: 10, color: C.slate, fontFace: FONT_BODY, valign: "top", margin: 0
      });
    });
  }

  // =========================================================================
  // SLIDE 12 — Available Datasets
  // =========================================================================
  {
    const s = lightSlide(pres);
    addHeader(s, "Available Datasets for RF Machine Learning", pres);

    // Current dataset callout
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.3, y: 0.88, w: 9.4, h: 0.52,
      fill: { color: C.navyMid }, line: { color: C.navyMid }
    });
    s.addText([
      { text: "Currently using: ", options: { color: C.slateLight } },
      { text: "RadioML 2018.01A", options: { bold: true, color: C.accentGold } },
      { text: "  ·  More datasets enable broader benchmarking, domain transfer, and real-world validation.", options: { color: C.iceBlue } },
    ], {
      x: 0.45, y: 0.88, w: 9.1, h: 0.52,
      fontSize: 12, fontFace: FONT_BODY, valign: "middle", margin: [0, 6]
    });

    const datasets = [
      {
        name: "RadioML 2016.10a / 2016.10b",
        org: "DeepSig",
        classes: "11 classes",
        samples: "220K samples",
        snr: "−20 to +18 dB",
        tag: "Benchmark",
        tagColor: C.teal,
        note: "Original RadioML benchmark. Smaller, well-studied. Good for quick iteration and comparison with early literature."
      },
      {
        name: "RadioML 2018.01A",
        org: "DeepSig / GNU Radio",
        classes: "24 classes",
        samples: "2.56M samples",
        snr: "−20 to +30 dB",
        tag: "Current",
        tagColor: C.green,
        note: "Largest publicly available AMC dataset. Current gold standard for deep learning benchmarks."
      },
      {
        name: "Sig53",
        org: "TorchSig / MITRE",
        classes: "53 classes",
        samples: "5.3M+ samples",
        snr: "−20 to +30 dB",
        tag: "Large-Scale",
        tagColor: "1D6A96",
        note: "DoD-funded, open-source. Includes impairments (fading, Doppler). More realistic than RadioML for operational environments."
      },
      {
        name: "ORACLE (WiFi Fingerprinting)",
        org: "UC San Diego",
        classes: "16 devices",
        samples: "~500K frames",
        snr: "Controlled lab",
        tag: "Fingerprinting",
        tagColor: "7C3AED",
        note: "RF device fingerprinting from WiFi transmitters. Demonstrates that hardware imperfections are learnable — extends AMC to emitter ID."
      },
      {
        name: "DARPA RFMLS Dataset",
        org: "DARPA / MIT Lincoln Lab",
        classes: "Real emitters",
        samples: "Varies",
        snr: "Operational SNR",
        tag: "Gov / Classified-adjacent",
        tagColor: "B45309",
        note: "RF Machine Learning Systems program. Real-world captures of known emitters — direct relevance to national security applications."
      },
      {
        name: "LTE / 5G NR Synthetic",
        org: "Various / MATLAB",
        classes: "Standards-based",
        samples: "Generatable",
        snr: "Configurable",
        tag: "Standards",
        tagColor: "475569",
        note: "Synthetically generated 4G/5G signals. Useful for testing model robustness on commercial waveforms present in shared spectrum."
      },
    ];

    datasets.forEach((d, i) => {
      const col = i % 2, row = Math.floor(i / 2);
      const x = 0.3 + col * 4.85, y = 1.52 + row * 1.35;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 4.6, h: 1.22,
        fill: { color: C.cardBg }, line: { color: C.cardBorder },
        shadow: makeShadow()
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 0.07, h: 1.22,
        fill: { color: d.tagColor }, line: { color: d.tagColor }
      });
      // Tag badge
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: x + 3.45, y: y + 0.1, w: 1.05, h: 0.22,
        fill: { color: d.tagColor, transparency: 80 },
        line: { color: d.tagColor, width: 0.75 }, rectRadius: 0.04
      });
      s.addText(d.tag, {
        x: x + 3.45, y: y + 0.1, w: 1.05, h: 0.22,
        fontSize: 7.5, bold: true, color: d.tagColor,
        fontFace: FONT_BODY, align: "center", valign: "middle", margin: 0
      });
      s.addText(d.name, {
        x: x + 0.15, y: y + 0.07, w: 3.2, h: 0.3,
        fontSize: 11.5, bold: true, color: C.navyMid, fontFace: FONT_TITLE, margin: 0
      });
      s.addText(`${d.org}  ·  ${d.classes}  ·  ${d.samples}  ·  SNR: ${d.snr}`, {
        x: x + 0.15, y: y + 0.38, w: 4.3, h: 0.22,
        fontSize: 9, color: C.slateLight, fontFace: FONT_BODY, margin: 0
      });
      s.addText(d.note, {
        x: x + 0.15, y: y + 0.6, w: 4.3, h: 0.56,
        fontSize: 10, color: C.slate, fontFace: FONT_BODY, valign: "top", margin: 0
      });
    });
  }

  // =========================================================================
  // SLIDE 13 — Raw Data Infographics & PNNL Use-Case Flow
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
    s.addText("Raw Data Infographics  &  PNNL Application Pipeline", {
      x: 0.35, y: 0, w: 9.3, h: 0.75,
      fontSize: 22, bold: true, color: C.white,
      fontFace: FONT_TITLE, valign: "middle", margin: 0
    });

    // Top row: embed images as base64 data URIs to survive PPTX merging
    const toB64 = (p) => "image/png;base64," + fs.readFileSync(p).toString("base64");

    s.addImage({ data: toB64(`${PLOT_DIR}/iq_waveforms.png`),
                 x: 0.2, y: 0.88, w: 3.1, h: 2.45,
                 sizing: { type: "contain", w: 3.1, h: 2.45 } });
    s.addImage({ data: toB64(`${PLOT_DIR}/constellations.png`),
                 x: 3.45, y: 0.88, w: 2.65, h: 2.45,
                 sizing: { type: "contain", w: 2.65, h: 2.45 } });
    s.addImage({ data: toB64(`${PLOT_DIR}/data_overview.png`),
                 x: 6.2, y: 0.88, w: 3.6, h: 2.45,
                 sizing: { type: "contain", w: 3.6, h: 2.45 } });

    // Caption bar
    const captions = [
      { x: 0.2,  w: 3.1,  text: "I/Q Waveforms\n6 modulations @ +10 dB" },
      { x: 3.45, w: 2.65, text: "Constellation Diagrams\nSNR: −10 / 0 / +18 dB" },
      { x: 6.2,  w: 3.6,  text: "Dataset Distribution\nSamples per SNR & modulation family" },
    ];
    captions.forEach(({ x, w, text }) => {
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 3.37, w, h: 0.42,
        fill: { color: "0A1A2A" }, line: { color: "1C3050" }
      });
      s.addText(text, {
        x, y: 3.37, w, h: 0.42,
        fontSize: 8.5, color: "#8BA8C0", fontFace: FONT_BODY,
        align: "center", valign: "middle", margin: 0
      });
    });

    // PNNL Application Pipeline — arrow flow
    s.addText("PNNL Application Pipeline", {
      x: 0.2, y: 3.9, w: 5.0, h: 0.32,
      fontSize: 12, bold: true, color: C.tealLt, fontFace: FONT_TITLE, margin: 0
    });

    const pipeline = [
      { label: "Raw RF\nCapture", sub: "Antenna / SDR\nI/Q samples" },
      { label: "CVNet-RF\nClassifier", sub: "Modulation ID\nin real-time" },
      { label: "Signal\nDatabase", sub: "Emitter catalog\n& history" },
      { label: "Threat\nAssessment", sub: "Prioritize &\nalert analysts" },
      { label: "Response /\nAction", sub: "Jam, track,\nor monitor" },
    ];

    const arrowColors = [C.teal, C.teal, C.accentGold, C.accentGold];
    pipeline.forEach((step, i) => {
      const bx = 0.2 + i * 1.94;
      const by = 4.28;
      const bw = 1.7, bh = 0.95;
      const bgColor = i === 1 ? C.teal : i >= 3 ? "7C3AED" : C.navyMid;
      s.addShape(pres.shapes.RECTANGLE, {
        x: bx, y: by, w: bw, h: bh,
        fill: { color: bgColor }, line: { color: i === 1 ? C.tealLt : "1C3050" },
        shadow: makeShadow()
      });
      s.addText(step.label, {
        x: bx, y: by + 0.05, w: bw, h: 0.45,
        fontSize: 10.5, bold: true, color: i === 1 ? C.navy : C.white,
        fontFace: FONT_TITLE, align: "center", valign: "middle", margin: 0
      });
      s.addText(step.sub, {
        x: bx, y: by + 0.5, w: bw, h: 0.4,
        fontSize: 8.5, color: i === 1 ? C.navy : "8BA8C0",
        fontFace: FONT_BODY, align: "center", valign: "top", margin: 0
      });

      // Arrow to next box
      if (i < pipeline.length - 1) {
        s.addShape(pres.shapes.RECTANGLE, {
          x: bx + bw + 0.03, y: by + bh / 2 - 0.04, w: 0.18, h: 0.08,
          fill: { color: arrowColors[i] || C.teal }, line: { color: arrowColors[i] || C.teal }
        });
      }
    });

    // Footer note
    s.addText("CVNet-RF classifies modulation types from raw I/Q — enabling automated SIGINT triage without subject matter expert involvement at the first stage.", {
      x: 0.2, y: 5.27, w: 9.6, h: 0.3,
      fontSize: 9, color: "3D5A73", fontFace: FONT_BODY, margin: 0
    });
  }

  const ADDENDUM = path.join(__dirname, "addendum.pptx");
  await pres.writeFile({ fileName: ADDENDUM });
  console.log("Addendum saved:", ADDENDUM);
}

build().catch(e => { console.error(e); process.exit(1); });
