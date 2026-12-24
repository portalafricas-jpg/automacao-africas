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

// barra de baixo (Início, Cidade, Esporte, Favoritos, Mais), y ≈ 839
await tocar(136, 839); await foto('cidade');
await tocar(202, 839); await foto('esporte');
await tocar(275, 839); await foto('favoritos');
await tocar(348, 839); await foto('mais');

// sino (alertas), no topo
await tocar(0, 0);
await tocar(404, 25); await foto('alertas');

// itens do menu Mais, quando aparecem pelo nome
for (const r of ['Política', 'Cultura', 'Agenda', 'Monte sua Home']) {
  await tocar(348, 839);
  const alvo = pagina.getByText(r, { exact: true }).first();
  if (await alvo.isVisible().catch(() => false)) { await alvo.click().catch(() => {}); await foto(r.toLowerCase().replace(/\s+/g, '-').normalize('NFD').replace(/[\u0300-\u036f]/g, '')); }
  else console.log('não achei no menu:', r);
}
await browser.close();
console.log('categorias salvas:', fs.readdirSync(SAIDA));
