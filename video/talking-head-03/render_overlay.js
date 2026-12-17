// Stage 3: render overlay.html to transparent PNG frames with the preinstalled Chromium.
// usage: node render_overlay.js all            -> work/ov/%05d.png
//        node render_overlay.js 1.2 5.5 ...    -> work/stills/t_<t>.png (overlay over the base frame)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const H = __dirname, W = path.join(H, 'work');
const cues = JSON.parse(fs.readFileSync(path.join(W, 'cues.json')));
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.addInitScript(c => { window.CUES = c; }, cues);
  await pg.goto('file://' + path.join(H, 'overlay.html')); await pg.evaluate(() => document.fonts.ready);
  const args = process.argv.slice(2);
  if (args[0] === 'all') {
    const out = path.join(W, 'ov'); fs.mkdirSync(out, { recursive: true });
    const n = Math.round(cues.duration * 30);
    for (let i = 0; i < n; i++) {
      await pg.evaluate(t => window.render(t), i / 30);
      await pg.screenshot({ path: path.join(out, String(i).padStart(5, '0') + '.png'), omitBackground: true });
      if (i % 150 === 0) console.log('frame', i, '/', n);
    }
  } else {
    const out = path.join(W, 'stills'); fs.mkdirSync(out, { recursive: true });
    for (const a of args) { await pg.evaluate(t => window.render(t), +a);
      await pg.screenshot({ path: path.join(out, `ov_${a}.png`), omitBackground: true }); }
  }
  await b.close();
})();
