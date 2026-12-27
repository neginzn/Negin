// node akron_gfx2.js jobs.json  -> renders each {kind,spec,dur,out,alpha} as a PNG (alpha) or JPEG sequence, 30 fps, and fails on overlapping / clipped text.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const { images, jobs } = JSON.parse(fs.readFileSync(process.argv[2])); const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); let bad = 0, nx = 0;
  const worker = async () => {
    const pg = await b.newPage({ viewport: { width: 1920, height: 1080 } }); await pg.goto('file://' + path.resolve(__dirname, 'akron_gfx2.html'));
    await pg.evaluate(async () => { for (const f of ['IX', 'IB', 'JB']) await document.fonts.load('40px ' + f); }); await pg.evaluate(m => window.load(m), images);
    while (nx < jobs.length) {
      const j = jobs[nx++]; fs.rmSync(j.out, { recursive: true, force: true }); fs.mkdirSync(j.out, { recursive: true }); const n = Math.round(j.dur * 30), seen = new Set();
      for (let f = 0; f < n; f++) {
        const r = await pg.evaluate(([k, t, d, s, al]) => { window.draw(k, t, d, s); const cv = document.getElementById('c'); return [window.check(), cv.toDataURL(al ? 'image/png' : 'image/jpeg', .95)]; }, [j.kind, f / 30, j.dur, j.spec, !!j.alpha]);
        r[0].forEach(e => seen.add(JSON.stringify(e))); fs.writeFileSync(path.join(j.out, String(f).padStart(4, '0') + (j.alpha ? '.png' : '.jpg')), Buffer.from(r[1].split(',')[1], 'base64'));
      }
      if (seen.size) { bad = 1; console.log('TEXT PROBLEM', j.kind, [...seen].slice(0, 8).join(' ')); }
    }
  };
  await Promise.all([1, 2, 3].map(worker)); await b.close(); console.log('graphics', jobs.length, bad ? 'WITH PROBLEMS' : 'clean'); process.exit(bad);
})();
