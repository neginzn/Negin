// node akron_preview.js jobs.json outdir -> checks the text of every graphic 4x per second and saves one near-final and one middle frame of each
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => { const { images, jobs } = JSON.parse(fs.readFileSync(process.argv[2])), O = process.argv[3], only = process.argv.slice(4); fs.mkdirSync(O, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), pg = await b.newPage({ viewport: { width: 1920, height: 1080 } }); pg.on('pageerror', e => console.log('ERR', e.message)); await pg.goto('file://' + path.resolve(__dirname, 'akron_gfx2.html'));
  await pg.evaluate(async () => { for (const f of ['IX', 'IB', 'JB']) await document.fonts.load('40px ' + f); }); await pg.evaluate(m => window.load(m), images); let i = 0;
  for (const j of jobs) { if (j.kind == 'call911' || (only.length && !only.includes(j.kind))) continue; const seen = new Set();
    for (let t = 0; t < j.dur; t += .25) (await pg.evaluate(([k, t, d, s]) => { window.draw(k, t, d, s); return window.check() }, [j.kind, t, j.dur, j.spec])).forEach(e => seen.add(JSON.stringify(e)));
    if (seen.size) console.log(j.v, j.kind, [...seen].slice(0, 6).join(' '));
    for (const [n, q] of [['a', .45], ['b', .9]]) { const u = await pg.evaluate(([k, t, d, s, l]) => { window.draw(k, t, d, s); const c = document.createElement('canvas'); c.width = 480; c.height = 270; const x = c.getContext('2d'); x.fillStyle = '#345'; x.fillRect(0, 0, 480, 270); x.drawImage(document.getElementById('c'), 0, 0, 480, 270); x.fillStyle = 'yellow'; x.font = '15px sans-serif'; x.fillText(l, 4, 14); return c.toDataURL('image/jpeg', .85) }, [j.kind, Math.round(j.dur * q * 30) / 30, j.dur, j.spec, j.v + ' ' + j.kind]); fs.writeFileSync(`${O}/${String(i).padStart(3, '0')}${n}.jpg`, Buffer.from(u.split(',')[1], 'base64')) } i++ }
  await b.close(); console.log('previewed', i) })();
