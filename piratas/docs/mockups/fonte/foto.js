const { chromium } = require('playwright');
(async () => {
  const [, , arquivo, saida, w, h] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +(w || 1600), height: +(h || 1200) }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('ERRO', e.message));
  await p.goto('file://' + arquivo); await p.waitForTimeout(800);
  await p.screenshot({ path: saida }); await b.close();
})();
