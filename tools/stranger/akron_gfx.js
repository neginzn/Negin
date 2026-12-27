// node akron_gfx.js kind spec.json dur outdir  -> PNG sequence with alpha (30 fps). Needs: require('playwright') (pre-installed).
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const [kind, specf, dur, out] = process.argv.slice(2); const spec = JSON.parse(fs.readFileSync(specf));
  fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const pg = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await pg.goto('file://' + path.resolve(__dirname, 'akron_gfx.html')); await pg.waitForTimeout(500); await pg.evaluate(() => document.fonts.ready);
  if (spec.photo) await pg.evaluate(src => new Promise(r => { const i = new Image(); i.onload = () => { window.PH = i; r(); }; i.src = src; }), 'file://' + spec.photo);
  if (spec.mapimg) await pg.evaluate(src => new Promise(r => { const i = new Image(); i.onload = () => { window.MP = i; r(); }; i.src = src; }), 'file://' + spec.mapimg);
  const n = Math.round(parseFloat(dur) * 30);
  for (let f = 0; f < n; f++) {
    await pg.evaluate(([k, t, d, s]) => window.draw(k, t, d, s), [kind, f / 30, parseFloat(dur), spec]);
    await pg.locator('#c').screenshot({ path: path.join(out, String(f).padStart(4, '0') + '.png'), omitBackground: true });
  }
  await b.close(); console.log('frames', n);
})();
