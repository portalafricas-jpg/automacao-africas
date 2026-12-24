// Cada tela começa de uma carga limpa da Home: toca na aba pelo nome (barra de baixo), no sino ou no menu Mais, confere que é a aba certa e tira a foto.
import { chromium } from 'playwright';
import fs from 'node:fs';

const URL = 'https://app-araraquara.africasplay.workers.dev/';
const SAIDA = 'telas-categorias';
fs.mkdirSync(SAIDA, { recursive: true });
const browser = await chromium.launch();

const abrir = async (aba = '') => {
  const p = await browser.newPage({ viewport: { width: 430, height: 932 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  await p.addInitScript(() => { localStorage.setItem('visto', 'true'); });
  await p.goto(aba ? `${URL}?aba=${aba}` : URL, { waitUntil: 'networkidle', timeout: 90000 });
  await p.waitForTimeout(6000);
  return p;
};
// Matéria aberta no lugar da aba: tem o texto de matéria (narração ou "Por Redação").
const eMateria = async (p) => (await p.getByText('Ouvir a matéria', { exact: true }).count()) > 0
  || (await p.getByText('Por Redação', { exact: false }).count()) > 0;
// Toca num texto visível na barra de baixo (y acima de 780 px) ou em qualquer lugar se não houver barra.
const tocarRodape = async (p, t) => {
  const itens = p.getByText(t, { exact: true });
  const n = await itens.count();
  for (let i = 0; i < n; i++) {
    const el = itens.nth(i);
    const box = await el.boundingBox().catch(() => null);
    if (box && box.y > 780) { await el.click({ force: true }); await p.waitForTimeout(2500); return true; }
  }
  return false;
};
const tocarTexto = async (p, t) => {
  const el = p.getByText(t, { exact: true }).first();
  if (await el.isVisible().catch(() => false)) { await el.click({ force: true }).catch(() => {}); await p.waitForTimeout(2000); return true; }
  return false;
};
const foto = async (p, nome) => { await p.screenshot({ path: `${SAIDA}/${nome}.png` }); console.log('foto:', nome); };

const trilhas = [
  ['esporte', async (p) => tocarRodape(p, 'Esporte')],
  ['mais', async (p) => tocarRodape(p, 'Mais')],
  ['politica', async (p) => (await tocarRodape(p, 'Mais')) && tocarTexto(p, 'Política')],
  ['cultura', async (p) => (await tocarRodape(p, 'Mais')) && tocarTexto(p, 'Cultura')],
  ['agenda', async (p) => (await tocarRodape(p, 'Mais')) && tocarTexto(p, 'Agenda')],
  ['monte-sua-home', async (p) => (await tocarRodape(p, 'Mais')) && tocarTexto(p, 'Monte sua Home')],
  ['alertas', async (p) => { await p.mouse.click(404, 25); await p.waitForTimeout(2500); return true; }],
];
const falhas = [];
const ATALHO = { esporte: 'esporte' };
const SO = process.env.SO || '';
for (const [nome, acao] of trilhas) {
  if (SO && nome !== SO) continue;
  const p = await abrir(ATALHO[nome] || '');
  const ok = ATALHO[nome] ? true : await acao(p);
  if (!ok) { console.log('não achei a aba:', nome); falhas.push(nome); await p.close(); continue; }
  if (await eMateria(p)) { console.log('matéria abriu no lugar da aba, não salvo:', nome); falhas.push(nome); await p.close(); continue; }
  // espera as imagens carregarem antes de tirar a foto
  await p.waitForLoadState('networkidle').catch(() => {});
  await p.evaluate(async () => { const imgs = [...document.images]; await Promise.all(imgs.map((i) => i.complete ? null : new Promise((r) => { i.onload = i.onerror = r; setTimeout(r, 8000); }))); });
  await p.waitForTimeout(3000);
  await foto(p, nome);
  await p.close();
}
await browser.close();
console.log('categorias salvas:', fs.readdirSync(SAIDA));
if (falhas.length) { console.log('falhas:', falhas.join(', ')); process.exit(1); }
