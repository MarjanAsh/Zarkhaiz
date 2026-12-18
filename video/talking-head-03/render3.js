// v003: render scene3.html twice: the BACK layer (background, key words, fan cards; opaque) and the FRONT layer
// (white UI over the presenter; transparent). usage: node render3.js all | node render3.js 1.2 5.5 ... (stills)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const H = __dirname, W = path.join(H, 'work');
const cues = JSON.parse(fs.readFileSync(path.join(W, 'cues3.json')));
(async () => {
  const b = await chromium.launch(); const args = process.argv.slice(2);
  for (const layer of ['back', 'front']) {
    const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    await pg.addInitScript(([c, l]) => { window.CUES = c; window.LAYER = l; }, [cues, layer]);
    await pg.goto('file://' + path.join(H, 'scene3.html')); await pg.evaluate(() => document.fonts.ready);
    const shot = async (t, file) => { await pg.evaluate(t => window.render(t), t);
      await pg.screenshot({ path: file, omitBackground: layer === 'front', type: layer === 'front' ? 'png' : 'jpeg', ...(layer === 'back' ? { quality: 96 } : {}) }); };
    const ext = layer === 'front' ? 'png' : 'jpg';
    if (args[0] === 'all') {
      const out = path.join(W, layer); fs.mkdirSync(out, { recursive: true });
      const n = Math.round(cues.duration * 30);
      for (let i = 0; i < n; i++) { await shot(i / 30, path.join(out, String(i).padStart(5, '0') + '.' + ext));
        if (i % 300 === 0) console.log(layer, i, '/', n); }
    } else {
      const out = path.join(W, 'stills3'); fs.mkdirSync(out, { recursive: true });
      for (const a of args) await shot(+a, path.join(out, `${layer}_${a}.${ext}`));
    }
    await pg.close();
  }
  await b.close();
})();
