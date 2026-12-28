// ENERGY-025 presentation as a native .pptx (P25). Reads pptx_content.json written by build_deck.py, so the slides
// carry the same text and numbers as the Claude Slides deck. Charts are native PowerPoint charts from the same CSVs.
// node 08_presentation/make_pptx.js
const pptxgen = require("pptxgenjs");
const path = require("path"), fs = require("fs");
const { applyTheme } = require("/root/.claude/skills/synced/e7059c23-f8ad-489a-b3ab-c79dceb3772e_c3a7e28c-66ca-4476-bc67-a64a4b84c8f5/pptx/scripts/apply_theme.js");
const H = __dirname;
const S = JSON.parse(fs.readFileSync(path.join(H, "pptx_content.json"), "utf8"));
const THEME = { name: "ENERGY-025", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "14213D", lt1: "FFFFFF", dk2: "2B3445", lt2: "F2F4F7", accent1: "2F6FB0", accent2: "B5561C", accent3: "3F8F52",
            accent4: "6B7487", accent5: "F0A46A", accent6: "9FB0C8", hlink: "2F6FB0", folHlink: "6B7487" } };
const pres = new pptxgen(); pres.layout = "LAYOUT_WIDE"; pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };
pres.title = "ENERGY-025 CSP thermal storage — results and recommendations"; pres.author = "ENERGY-025 project";
const C = pres.SchemeColor;
const W = 13.333, M = 0.6, CW = W - 2 * M;
const FOOT = "ENERGY-025 · preliminary academic design, not certified";
pres.defineSlideMaster({ title: "DARK", background: { color: "14213D" },
  objects: [{ text: { text: FOOT, options: { x: M, y: 6.95, w: 9, h: 0.3, fontSize: 10, color: "9FB0C8", margin: 0 } } }],
  slideNumber: { x: 12.2, y: 6.95, w: 0.6, h: 0.3, fontSize: 10, color: "9FB0C8", align: "right" } });
pres.defineSlideMaster({ title: "CONTENT", background: { color: "F7F6F2" },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 0.72, w: CW, h: 0.62, fontSize: 32, bold: true, color: C.text1, fontFace: "Cambria", margin: 0, valign: "top", align: "left" }, text: "" } },
            { text: { text: FOOT, options: { x: M, y: 6.95, w: 9, h: 0.3, fontSize: 10, color: "6B7487", margin: 0 } } }],
  slideNumber: { x: 12.2, y: 6.95, w: 0.6, h: 0.3, fontSize: 10, color: "6B7487", align: "right" } });

const secs = { cover: "Problem, options and design basis", vessel: "Storage vessel, pressure drop and balances", control: "Control, cost, sensitivity and window", vv: "Verification and recommendations" };
let sec = null;
function cards(sl, items, y, warnIdx) {
  const n = items.length, gap = 0.25, w = (CW - gap * (n - 1)) / n;
  items.forEach(([num, lbl], k) => {
    const x = M + k * (w + gap);
    sl.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 1.12, rectRadius: 0.08, fill: { color: k === warnIdx ? "FBEBDD" : "FFFFFF" },
      line: { color: "E2E5EA", width: 0.75 }, objectName: `card${k}` });
    sl.addText(num, { x: x + 0.18, y: y + 0.1, w: w - 0.36, h: 0.48, fontSize: 22, bold: true, color: C.text1, fontFace: "Cambria", margin: 0, isTextBox: true, fit: "shrink" });
    sl.addText(lbl, { x: x + 0.18, y: y + 0.58, w: w - 0.36, h: 0.48, fontSize: 11, color: "4A5568", margin: 0, valign: "top", isTextBox: true });
  });
  return y + 1.12 + 0.25;
}
function bullets(sl, items, x, y, w, h, warnIdx) {
  sl.addText(items.map((b, k) => ({ text: b, options: { bullet: true, breakLine: k < items.length - 1, color: k === warnIdx ? "9A4515" : "2B3445", paraSpaceAfter: 6 } })),
    { x, y, w, h, fontSize: 14, valign: "top", margin: 0, isTextBox: true, objectName: "bullets" });
}
function table(sl, t, x, y, w) {
  const all = [t.header].concat(t.rows);
  const len = t.header.map((_, j) => Math.max(...all.map(r => String(r[j]).length)));
  const tot = len.reduce((a, b) => a + Math.max(b, 6), 0);
  const colW = len.map(l => w * Math.max(l, 6) / tot);
  const cpi = 13.5;                                   // characters per inch at 12 pt Calibri (estimate, with margins)
  const rowH = all.map(r => 0.14 + 0.2 * Math.max(...r.map((c, j) => Math.ceil(String(c).length / Math.max(1, (colW[j] - 0.12) * cpi)))));
  const rows = [t.header.map(h => ({ text: h, options: { bold: true, color: "F7F6F2", fill: { color: "14213D" } } }))]
    .concat(t.rows.map((r, i) => r.map(c => ({ text: String(c), options: { color: "2B3445", fill: { color: i % 2 ? "F2F4F7" : "FFFFFF" } } }))));
  sl.addTable(rows, { x, y, w, colW, rowH, fontSize: 12, fontFace: "Calibri", border: { type: "solid", pt: 0.5, color: "D5DAE1" }, margin: 0.06, valign: "middle", objectName: "table" });
  return y + rowH.reduce((a, b) => a + b, 0);
}
function chart(sl, ch, x, y, w, h) {
  const data = ch.series.map(s => ({ name: s.name, labels: ch.labels, values: s.values }));
  const common = { x, y, w, h, showTitle: true, title: ch.title, titleFontSize: 12, titleColor: "14213D", titleFontFace: "+mn-lt",
    catAxisLabelColor: "4A5568", valAxisLabelColor: "4A5568", catAxisLabelFontSize: 10, valAxisLabelFontSize: 10,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", valGridLine: { color: "D5DAE1", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: ch.series.length > 1, legendPos: "b", legendFontSize: 10, legendFontFace: "+mn-lt", chartColors: ch.series.length > 1 ? ["2F6FB0", "B5561C", "3F8F52"] : ["2F6FB0"] };
  if (ch.type === "line") {
    sl.addChart(pres.charts.LINE, data, { ...common, lineSize: 2, lineDataSymbol: "none", catAxisLabelFrequency: 4,
      catAxisTitle: "Storage-side mass flow (kg/s)", showCatAxisTitle: true, catAxisTitleFontSize: 10, catAxisTitleColor: "4A5568",
      valAxisTitle: "Δp (kPa)", showValAxisTitle: true, valAxisTitleFontSize: 10, valAxisTitleColor: "4A5568" });
  } else {
    sl.addChart(pres.charts.BAR, data, { ...common, barDir: ch.labels.length > 4 && ch.series.length > 1 ? "bar" : "col", barGrouping: "clustered",
      showValue: ch.series.length === 1 || ch.labels.length <= 3, dataLabelPosition: "outEnd", dataLabelFontSize: 9, dataLabelColor: "2B3445",
      dataLabelFormatCode: "0.0", invertedColors: undefined });
  }
}

for (const s of S) {
  if (secs[s.id]) { sec = secs[s.id]; pres.addSection({ title: sec }); }
  const dark = s.kind === "cover" || s.kind === "closing";
  const sl = pres.addSlide({ masterName: dark ? "DARK" : "CONTENT", sectionTitle: sec });
  if (s.notes) sl.addNotes(s.notes);
  if (s.kind === "cover") {
    sl.addText(s.eyebrow, { x: M, y: 1.4, w: CW, h: 0.35, fontSize: 14, bold: true, color: "F0A46A", charSpacing: 2, margin: 0, isTextBox: true });
    sl.addText(s.title, { x: M, y: 1.9, w: 10.5, h: 1.8, fontSize: 40, bold: true, color: "F7F6F2", fontFace: "Cambria", margin: 0, valign: "top", isTextBox: true });
    sl.addText(s.lead, { x: M, y: 3.9, w: 10.5, h: 1.0, fontSize: 16, color: "BFCBDD", margin: 0, valign: "top", isTextBox: true });
    sl.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 5.2, w: 2.9, h: 0.5, rectRadius: 0.25, fill: { color: "F0A46A" }, line: { color: "F0A46A" } });
    sl.addText(s.tag, { x: M, y: 5.2, w: 2.9, h: 0.5, fontSize: 14, bold: true, color: "14213D", align: "center", valign: "middle", margin: 0, isTextBox: true });
    continue;
  }
  if (dark) {
    sl.addText(s.eyebrow, { x: M, y: 0.45, w: CW, h: 0.3, fontSize: 12, bold: true, color: "F0A46A", charSpacing: 2, margin: 0, isTextBox: true });
    sl.addText(s.title, { x: M, y: 0.8, w: CW, h: 0.7, fontSize: 32, bold: true, color: "F7F6F2", fontFace: "Cambria", margin: 0, isTextBox: true });
    sl.addText(s.lead, { x: M, y: 1.7, w: CW, h: 0.8, fontSize: 16, color: "BFCBDD", margin: 0, valign: "top", isTextBox: true });
    sl.addText(s.bullets.map((b, k) => ({ text: b, options: { bullet: true, breakLine: k < s.bullets.length - 1, color: "D7DEEA", paraSpaceAfter: 10 } })),
      { x: M, y: 2.7, w: CW, h: 3.8, fontSize: 16, valign: "top", margin: 0, isTextBox: true });
    continue;
  }
  sl.addText(s.eyebrow, { x: M, y: 0.4, w: CW, h: 0.28, fontSize: 12, bold: true, color: "B5561C", charSpacing: 2, margin: 0, isTextBox: true });
  sl.addText(s.title, { placeholder: "title" });
  let y = 1.42;
  if (s.lead) { sl.addText(s.lead, { x: M, y, w: CW, h: 0.62, fontSize: 14, color: "4A5568", margin: 0, valign: "top", isTextBox: true }); y += 0.78; }
  const warnCard = s.id === "vv" ? s.warn : -1, warnBul = (s.id === "vessel" || s.id === "control") ? s.warn : -1;
  if (s.cards && s.id !== "sensitivity") y = cards(sl, s.cards, y, warnCard);
  if (s.id === "boundary") { sl.addImage({ path: s.image_path, x: M + (CW - 3.45 * s.image_ar) / 2, y, w: 3.45 * s.image_ar, h: 3.45, altText: s.image_alt }); continue; }
  const hasRight = !!s.chart;
  const lw = hasRight ? 6.35 : CW;
  let ly = y;
  if (s.table) ly = table(sl, s.table, M, ly, lw) + 0.25;
  if (s.bullets) { const bh = Math.max(0.6, Math.min(6.8 - ly, 0.42 * s.bullets.length + 0.3)); bullets(sl, s.bullets, M, ly, lw, bh, warnBul); ly += bh + 0.1; }
  if (hasRight) chart(sl, s.chart, M + lw + 0.35, y, CW - lw - 0.35, Math.min(3.6, 6.8 - y));
  if (s.cards && s.id === "sensitivity") cards(sl, s.cards, Math.max(ly, y) + 0.05, -1);
}
pres.writeFile({ fileName: path.join(H, "ENERGY025_Presentation.pptx") }).then(async f => { await applyTheme(f, THEME); console.log("written", f); });
