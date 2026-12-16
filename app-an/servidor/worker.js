// Servidor do app Araraquara News (Cloudflare Workers, grátis).
// /api/home -> notícias do RSS geral do site + vídeo do dia + ônibus (conteudo.json). O resto são os arquivos do app (prévia web).
const RSS = 'https://www.araraquaranews.com.br/noticias.xml';
const URGENTE = /urgente|agora:|ao vivo|interditad|inc[êe]ndio|acidente grave|morre|morte/i;
const HORAS_URGENTE = 4;

const campo = (it, tag) => {
  const m = it.match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)<\\/${tag}>`, 'i'));
  return m ? m[1].replace(/^<!\[CDATA\[|\]\]>$/g, '').trim() : '';
};
const atributo = (it, tag) => { const m = it.match(new RegExp(`<${tag}[^>]*url="([^"]+)"`, 'i')); return m ? m[1] : ''; };
const limpa = (s) => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").trim();

async function noticias() {
  const r = await fetch(RSS, { headers: { 'User-Agent': 'Mozilla/5.0 (AppAraraquaraNews)' }, cf: { cacheTtl: 120 } });
  if (!r.ok) throw new Error('rss ' + r.status);
  const xml = await r.text();
  const itens = xml.split(/<item>/i).slice(1).map((b) => b.split(/<\/item>/i)[0]);
  return itens.map((it) => {
    const html = campo(it, 'content:encoded');
    const img = html.match(/<img[^>]+src="([^"]+)"/i);
    const titulo = limpa(campo(it, 'title'));
    const data = campo(it, 'pubDate');
    const idade = (Date.now() - new Date(data).getTime()) / 3600000;
    return {
      id: campo(it, 'guid') || campo(it, 'link'), titulo, link: campo(it, 'link'),
      resumo: limpa(campo(it, 'description')), html, categoria: limpa(campo(it, 'category')), data,
      autor: limpa(campo(it, 'dc:creator') || campo(it, 'author')),
      foto: atributo(it, 'media:content') || atributo(it, 'enclosure') || (img ? img[1] : ''),
      urgente: URGENTE.test(titulo) && idade < HORAS_URGENTE,
    };
  });
}

const TEMPO = 'https://api.open-meteo.com/v1/forecast?latitude=-21.79&longitude=-48.18&current=temperature_2m,weather_code,is_day&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=America%2FSao_Paulo&forecast_days=1';
function ceu(c) {
  if (c === 0) return ['Céu limpo', 'sunny-outline'];
  if (c <= 3) return ['Parcialmente nublado', 'partly-sunny-outline'];
  if (c <= 48) return ['Neblina', 'cloud-outline'];
  if (c <= 67 || (c >= 80 && c <= 82)) return ['Chuva', 'rainy-outline'];
  if (c >= 95) return ['Tempestade', 'thunderstorm-outline'];
  return ['Nublado', 'cloudy-outline'];
}
async function tempo() {
  const d = await (await fetch(TEMPO, { cf: { cacheTtl: 900 } })).json();
  const [texto, icone] = ceu(d.current.weather_code);
  return { agora: Math.round(d.current.temperature_2m), max: Math.round(d.daily.temperature_2m_max[0]), min: Math.round(d.daily.temperature_2m_min[0]),
    chuva: d.daily.precipitation_probability_max[0], texto, icone: d.current.is_day || !icone.includes('sunny') ? icone : 'moon-outline' };
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    const cors = { 'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json; charset=utf-8' };
    if (url.pathname === '/api/home') {
      const cache = caches.default;
      const chave = new Request(url.origin + '/api/home');
      let res = await cache.match(chave);
      if (res) return res;
      let extra = {};
      try { extra = await (await env.ASSETS.fetch(new Request(url.origin + '/conteudo.json'))).json(); } catch (e) {}
      let clima = null; try { clima = await tempo(); } catch (e) {}
      let lista = [], erro = null;
      try { lista = await noticias(); } catch (e) { erro = String(e.message || e); }
      res = new Response(JSON.stringify({ noticias: lista, video: extra.video || null, tempo: clima, onibus: extra.onibus || { linhas: [], avisos: [] }, erro }), {
        headers: { ...cors, 'Cache-Control': 'public, max-age=120' } });
      if (!erro) ctx.waitUntil(cache.put(chave, res.clone()));
      return res;
    }
    return env.ASSETS.fetch(req);
  },
};
