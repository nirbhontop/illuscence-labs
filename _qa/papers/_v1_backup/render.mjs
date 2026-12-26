import { chromium } from 'playwright-core';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

// usage: node render.mjs <input.html> <output.pdf> "<footer left text>"
const [, , input, output, leftText = 'Illuscence Labs · research paper'] = process.argv;
if (!input || !output) {
  console.error('usage: node render.mjs <input.html> <output.pdf> "<footer left>"');
  process.exit(1);
}

const browser = await chromium.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--font-render-hinting=none']
});
const page = await browser.newPage();
await page.goto(pathToFileURL(path.resolve(input)).href, { waitUntil: 'networkidle' });
await page.evaluate(async () => { await document.fonts.ready; });
await page.waitForTimeout(400);

const footer = `
<div style="width:100%;padding:0 16mm;font-family:Arial,Helvetica,sans-serif;font-size:7px;letter-spacing:.03em;color:#8a888f;display:flex;justify-content:space-between;align-items:center;">
  <span style="text-transform:uppercase;">${leftText}</span>
  <span style="text-transform:uppercase;letter-spacing:.08em;">Illuscence Labs · research papers</span>
  <span><span class="pageNumber"></span> / <span class="totalPages"></span></span>
</div>`;

await page.pdf({
  path: output,
  format: 'A4',
  printBackground: true,
  displayHeaderFooter: true,
  headerTemplate: '<span></span>',
  footerTemplate: footer,
  margin: { top: '15mm', bottom: '17mm', left: '16mm', right: '16mm' },
  preferCSSPageSize: false
});
console.log('rendered', output);
await browser.close();
