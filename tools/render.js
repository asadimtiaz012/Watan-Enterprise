// Render ad.html to PNG. Usage: node tools/render.js [scale]   (scale 1 => exactly 1080x1080)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const scale = Number(process.argv[2] || 1);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: scale });
  await page.goto('file://' + path.resolve(__dirname, '..', 'ad.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  const out = path.resolve(__dirname, '..', 'export', scale === 1 ? 'watan-freezer-stock-sale-1080.png' : `watan-freezer-stock-sale-1080@${scale}x.png`);
  await page.locator('#ad').screenshot({ path: out });
  console.log(out);
  await browser.close();
})();
