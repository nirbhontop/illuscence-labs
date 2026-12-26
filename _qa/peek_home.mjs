import { chromium } from 'playwright-core';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await b.newPage({ viewport: { width: 1440, height: 900 } });
await page.goto('http://127.0.0.1:4173/', { waitUntil: 'networkidle' });
await page.waitForTimeout(1500);
const info = await page.evaluate(() => ({
  heroes: document.querySelectorAll('.hero').length,
  sections: [...document.querySelectorAll('main > section')].map((s) => s.id + ':' + Math.round(s.getBoundingClientRect().top + scrollY) + ':' + Math.round(s.getBoundingClientRect().height)),
  footerTop: Math.round(document.querySelector('.footer').getBoundingClientRect().top + scrollY),
  bodyH: document.body.scrollHeight,
  htmlH: document.documentElement.scrollHeight
}));
console.log(JSON.stringify(info, null, 1));
for (const [name, sel] of [['papers', '#papers'], ['contact', '#contact'], ['footer', '.footer']]) {
  await page.locator(sel).scrollIntoViewIfNeeded();
  await page.waitForTimeout(900);
  await page.screenshot({ path: `E:/projects/coding/_qa/home_live_${name}.png` });
}
await b.close();
