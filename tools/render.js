// Render an ad HTML file to PNG.
// Usage: node tools/render.js [html=ad.html] [scale=1] [outName]
//   scale 1 => exactly 1080x1080
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const html = process.argv[2] || 'ad.html';
  const scale = Number(process.argv[3] || 1);
  const base = process.argv[4] || (html === 'ad.html' ? 'watan-freezer-stock-sale-1080' : path.basename(html, '.html') + '-1080');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: scale });
  await page.goto('file://' + path.resolve(__dirname, '..', html));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  const out = path.resolve(__dirname, '..', 'export', scale === 1 ? `${base}.png` : `${base}@${scale}x.png`);
  await page.locator('#ad').screenshot({ path: out });
  console.log(out);
  await browser.close();
})();
