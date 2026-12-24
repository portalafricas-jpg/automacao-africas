// Pula a abertura (marca como já visto), abre a Home e tira uma foto a cada rolagem, no tamanho de celular da App Store.
import { chromium } from 'playwright';
import fs from 'node:fs';

const URL = 'https://app-araraquara.africasplay.workers.dev/';
const SAIDA = 'telas-home';
fs.mkdirSync(SAIDA, { recursive: true });

const browser = await chromium.launch();
const pagina = await browser.newPage({ viewport: { width: 430, height: 932 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
await pagina.addInitScript(() => {
  localStorage.setItem('visto', 'true');
});
await pagina.goto(URL, { waitUntil: 'networkidle', timeout: 90000 });
await pagina.waitForTimeout(6000);

await pagina.screenshot({ path: `${SAIDA}/home-01.png` });
await fs.promises.writeFile(`${SAIDA}/textos-home.txt`, await pagina.locator('body').innerText());

for (let i = 2; i <= 12; i++) {
  await pagina.mouse.wheel(0, 900);
  await pagina.waitForTimeout(1200);
  await pagina.screenshot({ path: `${SAIDA}/home-${String(i).padStart(2, '0')}.png` });
}
await browser.close();
console.log('telas da Home salvas em', SAIDA, fs.readdirSync(SAIDA).length);
