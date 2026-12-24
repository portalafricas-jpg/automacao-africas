// Cada tela começa de uma carga limpa da Home: toca na aba (barra de baixo), no sino ou no menu Mais, e tira a foto.
import { chromium } from 'playwright';
import fs from 'node:fs';

const URL = 'https://app-araraquara.africasplay.workers.dev/';
const SAIDA = 'telas-categorias';
fs.mkdirSync(SAIDA, { recursive: true });
const browser = await chromium.launch();

const abrir = async () => {
  const p = await browser.newPage({ viewport: { width: 430, height: 932 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  await p.addInitScript(() => { localStorage.setItem('visto', 'true'); });
  await p.goto(URL, { waitUntil: 'networkidle', timeout: 90000 });
  await p.waitForTimeout(6000);
  return p;
};
const tocar = async (p, x, y) => { await p.mouse.click(x, y); await p.waitForTimeout(2000); };
const tocarTexto = async (p, t) => {
  const el = p.getByText(t, { exact: true }).first();
  if (await el.isVisible().catch(() => false)) { await el.click({ force: true }).catch(() => {}); await p.waitForTimeout(2000); return true; }
  return false;
};
const foto = async (p, nome) => { await p.screenshot({ path: `${SAIDA}/${nome}.png` }); console.log('foto:', nome); };

const trilhas = [
  ['esporte', async (p) => { await tocar(p, 202, 839); return true; }],
  ['mais', async (p) => tocar(p, 348, 839)],
  ['politica', async (p) => { await tocar(p, 348, 839); return tocarTexto(p, 'Política'); }],
  ['cultura', async (p) => { await tocar(p, 348, 839); return tocarTexto(p, 'Cultura'); }],
  ['agenda', async (p) => { await tocar(p, 348, 839); return tocarTexto(p, 'Agenda'); }],
  ['monte-sua-home', async (p) => { await tocar(p, 348, 839); return tocarTexto(p, 'Monte sua Home'); }],
  ['alertas', async (p) => { await tocar(p, 404, 25); return true; }],
];
for (const [nome, acao] of trilhas) {
  const p = await abrir();
  const ok = await acao(p);
  if (ok) await foto(p, nome); else console.log('não achei:', nome);
  await p.close();
}
await browser.close();
console.log('categorias salvas:', fs.readdirSync(SAIDA));
