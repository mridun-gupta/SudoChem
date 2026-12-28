// Local preview of the Slides deck files (browser rendering at 1920×1080; approximates the Slides viewer).
// node 08_presentation/preview_slides.js  → 08_presentation/preview/<id>.png
const puppeteer = require('/opt/npm-tools/node_modules/puppeteer');
const fs = require('fs'), path = require('path');
const H = __dirname, P = path.join(H, 'deck', 'project');
const deck = JSON.parse(fs.readFileSync(path.join(P, 'deck.json'), 'utf8'));
const css = fs.readFileSync(path.join(P, 'deck.css'), 'utf8');
const blobs = { '965927d409f01308a4f443b85bb75350': 'PFD_Base.png', 'fc953d1187e97dd366c8958a5b3c8173': 'fig_system_curve.png',
  '8c42603d049e5d0baf187f62ddfdfb01': 'fig_exergy.png', 'cb6b5befed6eea11cf34b9c031d4c73f': 'fig_lcoh.png', 'f5112a632e46568179234804b26c894f': 'fig_sandia_validation.png' };
(async () => {
  fs.mkdirSync(path.join(H, 'preview'), { recursive: true });
  const b = await puppeteer.launch({ args: ['--no-sandbox'] });
  const pg = await b.newPage(); await pg.setViewport({ width: 1920, height: 1080 });
  for (const id of deck.order) {
    let s = fs.readFileSync(path.join(P, 'slides', id + '.html'), 'utf8').replace(/<aside>[\s\S]*?<\/aside>/, '');
    s = s.replace(/\/_blob\/([0-9a-f]+)/g, (m, k) => 'file://' + path.join(H, '..', '07_report', 'figures', blobs[k]));
    const doc = `<!doctype html><html><head><style>*{margin:0;padding:0;box-sizing:content-box} td,th{padding:0.35em 0.6em;text-align:left} section{position:relative;width:1664px;height:808px;overflow:hidden;display:block} ${css}</style></head><body style="margin:0">${s}</body></html>`;
    fs.writeFileSync('/tmp/_slide.html', doc);
    await pg.goto('file:///tmp/_slide.html'); await new Promise(r => setTimeout(r, 300));
    await pg.screenshot({ path: path.join(H, 'preview', id + '.png'), clip: { x: 0, y: 0, width: 1920, height: 1080 } });
    const over = await pg.evaluate(() => { const sec = document.querySelector('section'); let m = 0; sec.querySelectorAll('*').forEach(el => { if (el.classList.contains('foot')) return; const r = el.getBoundingClientRect(); m = Math.max(m, r.bottom); }); return Math.round(m); });
    console.log(id, 'lowest content bottom px:', over);
  }
  await b.close();
})();
