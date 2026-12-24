// Abre cada aba pela barra de baixo, o sino e o menu Mais, e tira uma foto de cada tela (tamanho de celular).
import { chromium } from 'playwright';
import fs from 'node:fs';

const URL = 'https://app-araraquara.africasplay.workers.dev/';
const SAIDA = 'telas-categorias';
fs.mkdirSync(SAIDA, { recursive: true });

const browser = await chromium.launch();
const pagina = await browser.newPage({ viewport: { width: 430, height: 932 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
await pagina.addInitScript(() => { localStorage.setItem('visto', 'true'); });
await pagina.goto(URL, { waitUntil: 'networkidle', timeout: 90000 });
await pagina.waitForTimeout(6000);

const foto = async (nome) => {
  await pagina.waitForTimeout(1800);
  await pagina.screenshot({ path: `${SAIDA}/${nome}.png` });
  console.log('foto:', nome);
};
const tocar = async (x, y) => { await pagina.mouse.click(x, y); await pagina.waitForTimeout(1500); };

// Toca pelo texto: na barra de baixo (y maior que 760) ou no menu Mais (y menor que 760).
const tocarTexto = async (texto, deBaixo) => {
  const todos = pagina.getByText(texto, { exact: true });
  const n = await todos.count();
  for (let i = 0; i < n; i++) {
    const el = todos.nth(i);
    const caixa = await el.boundingBox().catch(() => null);
    if (!caixa) continue;
    const embaixo = caixa.y > 760;
    if (embaixo === deBaixo) { await el.click({ force: true }).catch(() => {}); await pagina.waitForTimeout(1500); return true; }
  }
  return false;
};
const voltarInicio = async () => { await tocarTexto('Início', true); await pagina.waitForTimeout(800); };

for (const [nome, rotulo] of [['cidade', 'Cidade'], ['esporte', 'Esporte'], ['favoritos', 'Favoritos']]) {
  await voltarInicio();
  if (await tocarTexto(rotulo, true)) await foto(nome); else console.log('não achei barra:', rotulo);
}
await voltarInicio();
if (await tocarTexto('Mais', true)) {
  await foto('mais');
  for (const [nome, rotulo] of [['politica', 'Política'], ['cultura', 'Cultura'], ['agenda', 'Agenda'], ['monte-sua-home', 'Monte sua Home']]) {
    if (await tocarTexto(rotulo, false)) await foto(nome); else console.log('não achei no menu:', rotulo);
    await voltarInicio();
    await tocarTexto('Mais', true);
  }
}
await voltarInicio();
const sino = pagina.locator('[aria-label*="otifica"], [aria-label*="lerta"]').first();
if (await sino.isVisible().catch(() => false)) { await sino.click({ force: true }); await foto('alertas'); } else console.log('sino não achado');
await browser.close();
console.log('categorias salvas:', fs.readdirSync(SAIDA));
