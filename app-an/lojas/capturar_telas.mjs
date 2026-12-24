// Tira fotos reais do app (versão web publicada) nas medidas das lojas e salva em app-an/lojas/telas/.
import { chromium } from 'playwright';
import fs from 'node:fs';

const URL = 'https://app-araraquara.africasplay.workers.dev/';
const SAIDA = 'telas';
fs.mkdirSync(SAIDA, { recursive: true });

const aparelhos = {
  iphone: { viewport: { width: 430, height: 932 }, scale: 3 }   // 1290 x 2796, medida da App Store
};

const browser = await chromium.launch();
const pagina = await browser.newPage({ viewport: aparelhos.iphone.viewport, deviceScaleFactor: aparelhos.iphone.scale, isMobile: true, hasTouch: true });
await pagina.goto(URL, { waitUntil: 'networkidle', timeout: 90000 });
await pagina.waitForTimeout(4000);

// Na tela Monte seu app, liga 4 assuntos pelo botão de cada linha e entra.
await pagina.getByText('Entrar no app', { exact: true }).first().waitFor({ timeout: 15000 }).catch(() => {});
if (await pagina.getByText('Entrar no app', { exact: true }).first().isVisible().catch(() => false)) {
  const chaves = pagina.locator('[role="switch"], input[type="checkbox"]');
  const total = await chaves.count();
  console.log('chaves encontradas:', total);
  const info = await pagina.evaluate(() => Array.from(document.querySelectorAll('[role="switch"], input[type="checkbox"]')).map(e => ({ tag: e.tagName, role: e.getAttribute('role'), checked: e.getAttribute('aria-checked') ?? e.checked, r: Math.round(e.getBoundingClientRect().x) + ',' + Math.round(e.getBoundingClientRect().y) })));
  console.log('interruptores:', JSON.stringify(info));
  const ligarPolitica = await pagina.getByText('Política', { exact: true }).first().boundingBox().catch(() => null);
  if (ligarPolitica) {
    const estaLigado = (await pagina.getByRole('switch').nth(4).getAttribute('aria-checked').catch(() => null)) === 'true';
    if (!estaLigado) await pagina.mouse.click(369, ligarPolitica.y + ligarPolitica.height / 2);
    await pagina.waitForTimeout(400);
  }
  for (const idx of [0, 1, 2]) {
    if (idx < total) {
      const c = chaves.nth(idx);
      const ligado = (await c.getAttribute('aria-checked')) === 'true' || (await c.isChecked().catch(() => false));
      if (!ligado) await c.click({ force: true }).catch(() => {});
      await pagina.waitForTimeout(300);
    }
  }
  await pagina.getByText('Entrar no app', { exact: true }).first().click().catch(() => {});
  await pagina.waitForTimeout(3000);
}

// Se aparecer a abertura, pula com o botão de continuar (quantas vezes forem preciso).
for (let i = 0; i < 6; i++) {
  const btn = pagina.getByText(/^(Continuar|Pular|Começar|Entrar no app|Entrar)$/).first();
  if (await btn.isVisible().catch(() => false)) { await btn.click(); await pagina.waitForTimeout(1200); } else break;
}
await pagina.waitForTimeout(1500);

// Inventário do texto visível (para conferir os rótulos reais das telas).
const textos = await pagina.locator('body').innerText();
fs.writeFileSync(`${SAIDA}/textos-inicio.txt`, textos);
await pagina.screenshot({ path: `${SAIDA}/inicio.png` });

const rotulos = ['Cidade', 'Esporte', 'Política', 'Cultura', 'Agenda', 'Monte sua Home'];
for (const r of rotulos) {
  const alvo = pagina.getByText(r, { exact: true }).first();
  if (await alvo.isVisible().catch(() => false)) {
    await alvo.click().catch(() => {});
    await pagina.waitForTimeout(2500);
    const nome = r.toLowerCase().replace(/\s+/g, '-').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    await pagina.screenshot({ path: `${SAIDA}/${nome}.png` });
    await fs.promises.writeFile(`${SAIDA}/textos-${nome}.txt`, await pagina.locator('body').innerText());
    await pagina.goBack().catch(() => {});
    await pagina.waitForTimeout(1500);
  } else {
    console.log('não achei o rótulo:', r);
  }
}
await browser.close();
console.log('telas salvas em', SAIDA, fs.readdirSync(SAIDA));
