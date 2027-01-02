// Servidor do app Araraquara News (Cloudflare Workers, grátis).
// /api/home -> notícias do RSS geral do site + vídeo do dia + ônibus (conteudo.json). O resto são os arquivos do app (prévia web).
const RSS = 'https://www.araraquaranews.com.br/noticias.xml';
const URGENTE = /urgente|agora:|ao vivo|interditad|inc[êe]ndio|acidente grave|morre|morte/i;
const HORAS_URGENTE = 4;

const campo = (it, tag) => {
  const m = it.match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)<\\/${tag}>`, 'i'));
  return m ? m[1].replace(/^<!\[CDATA\[|\]\]>$/g, '').trim() : '';
};
const atributo = (it, tag) => { const m = it.match(new RegExp(`<${tag}[^>]*url=["']([^"']+)["']`, 'i')); return m ? m[1] : ''; };
const imgDoHtml = (h) => { const m = h.match(/<img[^>]+(?:data-src|data-lazy-src|src)=["']([^"']+)["']/i); return m ? m[1] : ''; };
const limpa = (s) => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").trim();

async function ogImagem(link) {
  try {
    const pg = await fetch(link, { headers: { 'User-Agent': 'Mozilla/5.0 (AppAraraquaraNews)' }, cf: { cacheTtl: 3600 } });
    const h = (await pg.text()).slice(0, 200000);
    const og = h.match(/<meta[^>]+property=["']og:image["'][^>]*content=["']([^"']+)["']/i) || h.match(/<meta[^>]+content=["']([^"']+)["'][^>]*property=["']og:image["']/i);
    return og ? og[1].replace(/&amp;/g, '&') : '';
  } catch (e) { return ''; }
}

// 31/12/2026 (regra do Washington): o app lê direto as matérias do GitHub (feeds por categoria), não mais o RSS do site.
const FEEDS_GH = ['policial', 'cotidiano', 'politica', 'regiao', 'esporte', 'cultura'].map((c) => `https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/araraquara/feeds-app/${c}.xml`);
async function noticias() {
  const partes = await Promise.all(FEEDS_GH.map((u) => fetch(u, { headers: { 'User-Agent': 'Mozilla/5.0 (AppAraraquaraNews)' }, cf: { cacheTtl: 120 } }).then((r) => (r.ok ? r.text() : '')).catch(() => '')));
  let xml = partes.join('\n');
  if (!/<item>/i.test(xml)) {  // reserva: se o GitHub falhar, usa o RSS geral do site
    const r = await fetch(RSS, { headers: { 'User-Agent': 'Mozilla/5.0 (AppAraraquaraNews)' }, cf: { cacheTtl: 120 } });
    if (!r.ok) throw new Error('rss ' + r.status);
    xml = await r.text();
  }
  const itens = xml.split(/<item>/i).slice(1).map((b) => b.split(/<\/item>/i)[0]);
  const semPYT = (h) => (h || "").replace(/<p[^>]*>\s*(<iframe[^>]*youtu[^>]*><\/iframe>)\s*<\/p>/gi, "<figure>$1</figure>");
  const lista = itens.map((it) => {
    const html = semPYT(campo(it, 'content:encoded')).replace(/(<h[1-6][^>]*>\s*Trailer\s*:?\s*<\/h[1-6]>|<p[^>]*>\s*<strong>\s*Trailer\s*:?\s*<\/strong>\s*<\/p>|<p[^>]*>\s*Trailer\s*:?\s*<\/p>)\s*<p[^>]*>\s*([A-Za-z0-9_-]{11})\s*<\/p>/gi, '$1<figure><iframe src="https://www.youtube-nocookie.com/embed/$2"></iframe></figure>');
    const img = html.match(/<img[^>]+src="([^"]+)"/i);
    const titulo = limpa(campo(it, 'title'));
    const data = campo(it, 'pubDate');
    const idade = (Date.now() - new Date(data).getTime()) / 3600000;
    return {
      id: campo(it, 'guid') || campo(it, 'link'), titulo, link: campo(it, 'link'),
      resumo: limpa(campo(it, 'description')), html, categoria: limpa(campo(it, 'category')), data,
      autor: limpa(campo(it, 'dc:creator') || campo(it, 'author')),
      foto: atributo(it, 'media:content') || atributo(it, 'media:thumbnail') || atributo(it, 'enclosure') || imgDoHtml(html),
      urgente: URGENTE.test(titulo) && idade < HORAS_URGENTE,
    };
  });
  // sem foto no RSS: pega a imagem principal (og:image) da própria matéria, até 8 por vez
  let buscas = 0;
  for (const n of lista) {
    if (n.foto || !n.link || buscas >= 8) continue;
    buscas++;
    n.foto = await ogImagem(n.link);
  }
  return lista;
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
// Instagram do Araraquara News (API oficial da Meta; a chave fica no cofre do Cloudflare, vinda do cofre do GitHub).
async function instagram(env) {
  if (!env.META_TOKEN || !env.IG_AN) return [];
  const campos = 'id,caption,media_type,media_url,thumbnail_url,permalink,timestamp';
  const r = await fetch(`https://graph.facebook.com/v26.0/${env.IG_AN}/media?fields=${campos}&limit=12&access_token=${env.META_TOKEN}`, { cf: { cacheTtl: 900 } });
  if (!r.ok) return [];
  const d = await r.json();
  return (d.data || []).map((m) => ({ id: m.id, foto: m.media_type === 'VIDEO' ? m.thumbnail_url : m.media_url, video: m.media_type === 'VIDEO',
    texto: (m.caption || '').split('\n')[0].slice(0, 90), link: m.permalink, data: m.timestamp })).filter((m) => m.foto);
}
// Arquivo próprio do app (Cloudflare KV, grátis): o site só manda as 15 últimas; aqui guardamos as 150 mais recentes.
async function arquivo(env, novas) {
  if (!env.ARQ || !novas.length) return novas;
  let arq = []; try { arq = JSON.parse((await env.ARQ.get('materias')) || '[]'); } catch (e) {}
  const mapa = new Map(arq.map((n) => [n.id, { ...n, urgente: false }]));
  const temNova = novas.some((n) => !mapa.has(n.id));
  novas.forEach((n) => mapa.set(n.id, n));
  // matéria guardada sem foto (antes da correção): busca a imagem da própria matéria, até 6 por abertura
  let preencheu = false, buscas = 0;
  for (const n of mapa.values()) {
    if (n.foto || !n.link || buscas >= 6) continue;
    buscas++; n.foto = await ogImagem(n.link); if (n.foto) preencheu = true;
  }
  const vistos = new Set();
  const lista = [...mapa.values()].sort((a, b) => new Date(b.data) - new Date(a.data)).filter((n) => {
    const r = slug(n.resumo || '').slice(0, 60); if (r && vistos.has(r)) return false; if (r) vistos.add(r); return true;
  });
  // falecimentos ficam 30 dias (para o "Ver todos" das funerárias), fora do limite das 150
  const luto = (n) => /falecimento/i.test(n.categoria || '');
  const mes = Date.now() - 30 * 86400000;
  const final = [...lista.filter((n) => !luto(n)).slice(0, 150), ...lista.filter((n) => luto(n) && new Date(n.data).getTime() > mes)]
    .sort((a, b) => new Date(b.data) - new Date(a.data));
  // KV grátis = 1.000 gravações/dia: só grava se a lista guardada mudou de verdade.
  // (Antes, matéria repetida ou fora das 150 contava como "nova" a cada abertura e regravava sempre.)
  const ids = (l) => l.map((n) => n.id + (n.foto ? '+' : '-')).join('|');
  if ((temNova || preencheu) && ids(final) !== ids(arq)) await env.ARQ.put('materias', JSON.stringify(final));
  return final;
}
// Semana inteira: as matérias que o nosso robô publicou (repositório público), para os blocos não ficarem vazios.
const PUBLICADAS = 'https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/araraquara/estado/publicadas.json';
// o prefixo "Urgente:" não muda a matéria (senão a mesma notícia aparecia duas vezes)
const slug = (t) => t.replace(/^\s*urgente:?\s*/i, '').replace(/[ºª]/g, '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
async function semana() {
  const r = await fetch(PUBLICADAS, { cf: { cacheTtl: 1800 } });
  if (!r.ok) return [];
  const lista = await r.json();
  NOTAS.clear();
  lista.forEach((m) => m.titulo && NOTAS.set(slug(m.titulo), { nota: m.nota, prioridade: m.prioridade, credito: m.credito_imagem || '' }));
  const limite = Date.now() - 7 * 86400000;
  const agora = (m) => /araraquara\s*agora|araraquaraagora/i.test([m.link, m.veiculo, m.fonte_nome].join(' '));  // Araraquara Agora fora de tudo (26/12)
  return lista.filter((m) => m.titulo && m.publicado_em && !agora(m) && new Date(m.publicado_em).getTime() > limite).map((m) => {
    const url = 'https://www.araraquaranews.com.br/noticia/' + slug(m.titulo);
    return { id: url, titulo: m.titulo, link: url, resumo: m.linha_fina || '', html: semPYT(m.corpo_html || ''), categoria: m.categoria || '',
      data: new Date(m.publicado_em).toUTCString(), autor: '', foto: m.imagem || '', credito: m.credito_imagem || '', urgente: false };
  });
}

const NOTAS = new Map();
// Mesma pauta publicada duas vezes com títulos diferentes (o robô às vezes repete): fica a primeira da lista
// (a do site vem antes) quando o assunto é o mesmo e os títulos dividem metade ou mais das palavras fortes, em até 2 dias.
const PALAVRAS_FRACAS = new Set(['de', 'da', 'do', 'das', 'dos', 'e', 'em', 'no', 'na', 'nos', 'nas', 'a', 'o', 'as', 'os', 'para', 'com', 'por', 'um', 'uma', 'ao', 'que', 'se', 'sua', 'seu',
  'abre', 'abrem', 'vaga', 'vagas', 'emprego', 'araraquara', 'ferroviaria', 'regiao', 'cidade', 'matao', 'sao', 'carlos', 'prefeitura', 'tem', 'sera', 'nesta', 'neste', 'apos', 'mais']);
const fortes = (t) => new Set(slug(t).split('-').filter((w) => w.length > 2 && !PALAVRAS_FRACAS.has(w)));
function semRepetidas(lista) {
  const ficam = [];
  for (const n of lista) {
    const a = fortes(n.titulo); const tn = new Date(n.data).getTime();
    const igual = ficam.some((m) => {
      if ((m.categoria || '').toLowerCase() !== (n.categoria || '').toLowerCase() || /falecimento/i.test(n.categoria || '')) return false;
      if (Math.abs(new Date(m.data).getTime() - tn) > 2 * 86400000) return false;
      const b = fortes(m.titulo); let c = 0; a.forEach((w) => b.has(w) && c++);
      return c / Math.min(a.size, b.size) >= 0.5;
    });
    if (!igual) ficam.push(n);
  }
  return ficam;
}
// Peso de manchete: a nota que a inteligência do robô deu à pauta, mais urgência e assunto local,
// menos idade e menos rotina (boletim, previsão, vagas, agenda), para o destaque ser o assunto do dia e não o último do RSS.
const ROTINA = /boletim|previs[ãa]o|vagas?|concurso|inscri[çc]|agenda|programa[çc][ãa]o|cursinho|campanha de vacina|hor[áa]rio especial|fecham em|funcionamento/i;
function peso(n) {
  const m = NOTAS.get(slug(n.titulo)) || {};
  const horas = Math.max(0, (Date.now() - new Date(n.data).getTime()) / 3600000);
  let p = (m.nota || 6) + (m.prioridade === 'breaking' ? 2 : m.prioridade === 'alta' ? 1 : 0) - horas / 8;
  if (/araraquara|ferrovi[áa]ria/i.test(n.titulo)) p += 1;
  if (ROTINA.test(n.titulo)) p -= 3;
  if (!n.foto) p -= 2;
  if (n.urgente) p += 5;
  return Math.round(p * 10) / 10;
}

// Filmes em cartaz no Moviecom Jaraguá, lidos da programação pública do cinema pelo próprio servidor do app
// (autorizado pelo Washington em 17/12/2026). Lê uma vez por dia, às 6h (horário de Brasília), e não troca antes; se o site não responder, fica a lista conferida (filmes.json).
const MOVIECOM = 'https://moviecom.com.br';
const UA = { 'User-Agent': 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36', 'Accept-Language': 'pt-BR' };
const textoLimpo = (x) => limpa(x || '').replace(/&#8211;|&ndash;/g, '–').replace(/\s+/g, ' ').trim();
async function moviecomAoVivo() {
  const r1 = await fetch(MOVIECOM + '/cinema/araraquara-jaragua/', { headers: UA, redirect: 'manual' });
  const biscoito = (r1.headers.getSetCookie ? r1.headers.getSetCookie() : []).map((c) => c.split(';')[0]).join('; ');
  // o site responde com redirecionamento para a escolha da praça, mas a programação já vem no corpo da resposta
  const r2 = await fetch(MOVIECOM + '/cinema/araraquara-jaragua/em-cartaz/', { headers: { ...UA, Cookie: biscoito }, redirect: 'manual' });
  const pag = await r2.text();
  const filmes = [];
  for (const b of pag.split(/class="coluna-filme"/).slice(1)) {
    const id = (b.match(/\?filmes=([\w-]+)/) || [])[1];
    if (!id || filmes.some((f) => f.id === id)) continue;
    const info = b.match(/class="duracao[^"]*">\s*(\d+)\s*minutos\s*·\s*([^<]+)/);
    const sessoes = [];
    for (const lin of b.split(/<tr>/).slice(1)) {
      const sala = (lin.match(/Sala\s*\d+/) || [])[0];
      const horas = [...lin.matchAll(/vendasessao[^"]*">\s*(\d{1,2}:\d{2})/g)].map((m) => m[1]);
      if (sala && horas.length) sessoes.push({ tipo: (lin.match(/class="icon-tipo[^"]*">\s*([A-Z]+)/) || [])[1] || '', sala, horas });
    }
    filmes.push({ id, nome: textoLimpo((b.match(/class="tit">([^<]+)/) || [])[1] || id).replace(' – ', ': '),
      cartaz: (b.match(/<img\s+src="([^"]+)"/) || [])[1] || '', duracao: info ? +info[1] : 0, genero: info ? textoLimpo(info[2]) : '',
      classificacao: textoLimpo((b.match(/class="classificacao[^"]*">([^<]+)/) || [])[1] || ''),
      comprar: ((b.match(/href="([^"]*vendafilme[^"]+)"/) || [])[1] || '').replace(/&amp;/g, '&'), sessoes, trailer: '' });
  }
  for (const f of filmes) {
    try {
      const pf = await (await fetch(`${MOVIECOM}/?filmes=${f.id}`, { headers: { ...UA, Cookie: biscoito }, redirect: 'manual' })).text();
      const y = pf.match(/youtube(?:-nocookie)?\.com\/(?:embed\/|watch\?v=)([\w-]{11})|youtu\.be\/([\w-]{11})/);
      if (y) f.trailer = y[1] || y[2];
      const sin = pf.match(/SINOPSE[\s\S]{0,300}?<p[^>]*>([\s\S]*?)<\/p>/i);
      if (sin) f.texto = textoLimpo(sin[1]);
    } catch (e) {}
  }
  filmes.sort((a, b) => b.sessoes.reduce((s, x) => s + x.horas.length, 0) - a.sessoes.reduce((s, x) => s + x.horas.length, 0));
  return filmes;
}
// Novidades do Moviecom (moviecom.com.br/novidades): a matéria de destaque do lançamento costuma sair na segunda ou terça.
async function novidadesMoviecom() {
  const r = await fetch(MOVIECOM + '/novidades/', { headers: UA, redirect: 'manual' });
  const pag = await r.text();
  const lista = [];
  for (const m of pag.matchAll(/href="(https:\/\/moviecom\.com\.br\/(\d{4})\/(\d{2})\/(\d{2})\/[\w-]+\/?)"/g)) {
    if (lista.some((x) => x.link === m[1])) continue;
    lista.push({ link: m[1], data: `${m[2]}-${m[3]}-${m[4]}` });
  }
  const recentes = lista.filter((x) => Date.now() - new Date(x.data).getTime() < 10 * 86400000).slice(0, 6);
  for (const n of recentes) {
    try {
      const p = await (await fetch(n.link, { headers: UA, redirect: 'manual' })).text();
      n.titulo = textoLimpo((p.match(/<h1[^>]*>([\s\S]*?)<\/h1>/) || p.match(/<title>([^<]+)/) || [])[1] || '').replace(/\s*[-–|»].*Moviecom.*$/i, '');
      n.imagem = (p.match(/property="og:image"\s+content="([^"]+)"/) || [])[1] || '';
      const y = p.match(/youtube(?:-nocookie)?\.com\/(?:embed\/|watch\?v=)([\w-]{11})|youtu\.be\/([\w-]{11})/);
      n.trailer = y ? (y[1] || y[2]) : '';
      const corpo = (p.match(/<div[^>]+class="[^"]*(?:entry-content|post-content|conteudo|noticia)[^"]*"[^>]*>([\s\S]*?)<\/div>\s*<\/div>/) || [])[1] || p;
      n.texto = [...corpo.matchAll(/<p[^>]*>([\s\S]*?)<\/p>/g)].map((x) => textoLimpo(x[1])).filter((x) => x.length > 60).slice(0, 8).join('\n\n');
    } catch (e) {}
  }
  return recentes.filter((n) => n.titulo);
}
async function filmesDoDia(env, conferidos) {
  const hoje = new Date(Date.now() - 3 * 3600000).toISOString().slice(0, 10);
  if (env.ARQ) { try { const g = JSON.parse((await env.ARQ.get('moviecom')) || 'null'); if (g && g.dia === hoje && g.filmes.length) return g; } catch (e) {} }
  let filmes = []; let erro = '';
  try { filmes = await moviecomAoVivo(); } catch (e) { erro = String(e && e.message || e); }
  const base = (conferidos && conferidos.filmes) || [];
  if (!filmes.length) return { fonte: 'lista conferida', filmes: base, dia: hoje, erro };
  filmes.forEach((f) => { const b = base.find((x) => x.id === f.id) || {}; f.trailer = f.trailer || b.trailer || ''; f.texto = f.texto || b.texto || ''; f.classificacao = f.classificacao || b.classificacao || ''; });
  let novidades = []; try { novidades = await novidadesMoviecom(); } catch (e) {}
  const g = { fonte: 'Moviecom Shopping Jaraguá (site do cinema)', filmes, novidades, dia: hoje, quando: Date.now() };
  if (env.ARQ) await env.ARQ.put('moviecom', JSON.stringify(g));
  return g;
}

// Jogos da Ferroviária com narração de Diego Souza: canal De Bate e Pronto no YouTube (lista pública, sem chave).
const CANAL_JOGOS = 'UCpuzaGV69cUAJlZkodxiRcA';
// Vídeos de um canal do YouTube pela lista pública (sem chave).
async function canal(id, filtro) {
  const r = await fetch(`https://www.youtube.com/feeds/videos.xml?channel_id=${id}`, { cf: { cacheTtl: 1800 } });
  if (!r.ok) return [];
  const x = await r.text();
  return x.split('<entry>').slice(1).map((e) => ({ id: (e.match(/<yt:videoId>([^<]+)/) || [])[1], titulo: limpa((e.match(/<title>([^<]+)/) || [])[1] || ''),
    data: (e.match(/<published>([^<]+)/) || [])[1] })).filter((j) => j.id && (!filtro || filtro.test(j.titulo))).slice(0, 12);
}
const jogos = () => canal(CANAL_JOGOS, /ferrovi/i);
// Sessões e vídeos da TV Câmara de Araraquara (canal oficial @TVCMA-Araraquara).
const CANAL_CAMARA = 'UCOm4dGplm5whUcUQXhrtreQ';

// Vídeos do YouTube que estão dentro das matérias do site.
function videosDasMaterias(lista) {
  const vistos = new Set(); const out = [];
  for (const n of lista) {
    for (const m of (n.html || '').matchAll(/youtube(?:-nocookie)?\.com\/(?:embed\/|watch\?v=)([\w-]{11})|youtu\.be\/([\w-]{11})/g)) {
      const id = m[1] || m[2];
      if (vistos.has(id)) continue;
      vistos.add(id); out.push({ id, titulo: n.titulo, materia: n.id, cat: n.categoria, data: n.data });
    }
  }
  return out.slice(0, 12);
}

async function tempo() {
  const d = await (await fetch(TEMPO, { cf: { cacheTtl: 900 } })).json();
  const [texto, icone] = ceu(d.current.weather_code);
  return { agora: Math.round(d.current.temperature_2m), max: Math.round(d.daily.temperature_2m_max[0]), min: Math.round(d.daily.temperature_2m_min[0]),
    chuva: d.daily.precipitation_probability_max[0], texto, icone: d.current.is_day || !icone.includes('sunny') ? icone : 'moon-outline' };
}


// ---------- Avisos no celular (fase 5) ----------
// Lista de celulares inscritos no KV (chave tk:<token>), com os assuntos (iguais aos da Home) e as linhas favoritas.
// A cada 10 minutos: urgentes para todos; assunto escolhido no máximo 2 por assunto por dia (as de maior peso);
// mudança na tabela da NovoCard para quem favoritou a linha. Envio pelo serviço gratuito do Expo.
// Categorias: manter igual ao marca.js (chaves) e ao App.js (CRIME, EMPREGO).
const CATS = [['cidade', ['cidade', 'cotidiano', 'saude', 'educacao', 'meio ambiente', 'meio-ambiente', 'pet', 'falecimento', 'tempo', 'geral']], ['politica', ['politica']], ['policial', ['policial', 'policia', 'seguranca']], ['esporte', ['esporte', 'futebol', 'ferroviaria']], ['cultura', ['cultura', 'agenda', 'cinema', 'lazer']], ['regiao', ['regiao']], ['emprego', ['emprego', 'vagas']], ['brasil', ['brasil', 'mundo', 'economia', 'tecnologia', 'internacional']]];
const NOME_CAT = { cidade: 'Cotidiano', politica: 'Política', policial: 'Policial', esporte: 'Esporte', cultura: 'Cultura', regiao: 'Região', emprego: 'Emprego', brasil: 'Brasil e Mundo' };
const sa = (t) => (t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const CRIME_AV = /\b(pres[oa]s?|prende[mu]?|pris[ãa]o|tr[áa]fico|traficante|assalt\w*|roub\w*|furt\w*|homic[íi]dio|assassin\w*|esfaque\w*|facada|baleado|apreendid\w*|flagrante|estupro|latroc[íi]nio)\b/i;
const EMPREGO_AV = /\bvagas?\b|concurso|processo seletivo|est[áa]gio|jovem aprendiz/i;
function catDe(n) {
  if (CRIME_AV.test(n.titulo) && !/acidente|colis[ãa]o|esporte|falecimento/i.test(`${n.titulo} ${sa(n.categoria)}`)) return 'policial';
  if (EMPREGO_AV.test(n.titulo) && !/policial|esporte/i.test(sa(n.categoria))) return 'emprego';
  const c = CATS.find(([, ks]) => ks.some((k) => sa(n.categoria).includes(k)));
  return c ? c[0] : 'cidade';
}
async function inscritos(env) {
  const lista = []; let cursor;
  do {
    const r = await env.ARQ.list({ prefix: 'tk:', cursor });
    // temas e linhas vêm junto na listagem (metadados): sem uma leitura por celular
    for (const k of r.keys) { try { const v = k.metadata || JSON.parse(await env.ARQ.get(k.name)); if (v) lista.push(v); } catch (e) {} }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  return lista;
}
async function mandarExpo(env, msgs) {
  for (let i = 0; i < msgs.length; i += 100) {
    try {
      const r = await fetch('https://exp.host/--/api/v2/push/send', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(msgs.slice(i, i + 100)) });
      const d = await r.json();
      // celular que desinstalou o app: tira da lista
      (d.data || []).forEach((x, j) => { if (x.status === 'error' && x.details && x.details.error === 'DeviceNotRegistered') env.ARQ.delete('tk:' + msgs[i + j].to); });
    } catch (e) {}
  }
}
async function enviarAvisos(env) {
  if (!env.ARQ) return;
  const hoje = new Date(Date.now() - 3 * 3600000).toISOString().slice(0, 10);
  let est = {}; let antes = '{}'; try { antes = (await env.ARQ.get('av:estado')) || '{}'; est = JSON.parse(antes); } catch (e) {}
  // a virada do dia guarda 'comecou' (senão a 1ª rodada de cada dia marcava tudo como visto e não mandava nada)
  if (est.dia !== hoje) est = { dia: hoje, por: {}, ids: (est.ids || []).slice(-300), onibus: est.onibus, comecou: est.comecou };
  const enviar = [];
  // notícias novas (últimas 3 horas, ainda não avisadas)
  let ns = []; try { ns = await noticias(); } catch (e) {}
  const novas = ns.filter((n) => !est.ids.includes(n.id) && (Date.now() - new Date(n.data).getTime()) < 3 * 3600000);
  if (!est.comecou) { est.comecou = true; est.ids.push(...ns.map((n) => n.id)); } // primeira rodada: só marca o que já existe
  else {
    const urg = novas.filter((n) => n.urgente);
    const comuns = novas.filter((n) => !n.urgente).sort((a, b) => peso(b) - peso(a));
    urg.forEach((n) => enviar.push({ n, cat: catDe(n), todos: true }));
    comuns.forEach((n) => { const c = catDe(n); if ((est.por[c] || 0) < 2) { est.por[c] = (est.por[c] || 0) + 1; enviar.push({ n, cat: c }); } });
    est.ids.push(...novas.map((n) => n.id));
  }
  // mudança de horário das linhas (onibus.json traz versao e mudou)
  let on = null; try { on = await (await env.ASSETS.fetch(new Request('https://app-araraquara.africasplay.workers.dev/onibus.json'))).json(); } catch (e) {}
  const mudouLinha = on && on.versao && on.versao !== est.onibus && est.onibus !== undefined ? (on.mudou || []) : [];
  if (on && on.versao) est.onibus = on.versao;
  if (enviar.length || mudouLinha.length) {
    const pessoas = await inscritos(env);
    const msgs = [];
    for (const p of pessoas) {
      for (const e of enviar) {
        if (e.todos || (p.temas || []).includes(e.cat)) msgs.push({ to: p.token, title: e.todos ? 'Urgente' : NOME_CAT[e.cat], body: e.n.titulo, data: { tipo: 'materia', id: e.n.id, link: e.n.link || '', n: { id: e.n.id, titulo: e.n.titulo || '', foto: e.n.foto || '', link: e.n.link || '', categoria: e.n.categoria || '', data: e.n.data || '', resumo: e.n.resumo || '' } }, sound: 'default', channelId: 'noticias', ...(e.n.foto ? { richContent: { image: 'https://app-araraquara.africasplay.workers.dev/img?u=' + encodeURIComponent(e.n.foto) } } : {}) });
      }
      for (const id of mudouLinha) {
        const l = (on.linhas || []).find((x) => x.id === id);
        if (l && (p.linhas || []).includes(id) && (p.temas || []).includes('onibus')) msgs.push({ to: p.token, title: 'Ônibus', body: `A linha ${l.nome} mudou de horário. Toque para ver a tabela nova.`, data: { tipo: 'linha', id }, sound: 'default', channelId: 'onibus' });
      }
    }
    await mandarExpo(env, msgs);
  }
  // só grava a ficha quando algo mudou (economiza as gravações grátis do KV)
  const depois = JSON.stringify(est);
  if (depois !== antes) await env.ARQ.put('av:estado', depois);
}

export default {
  // 6h de Brasília: relê a programação do Moviecom para o dia (o app e o robô das matérias usam esta leitura)
  async scheduled(evento, env, ctx) {
    // a cada minuto: refaz a cópia da Home (apaga a guardada e monta de novo, que fica no cache por 2 min)
    if (evento.cron === '* * * * *') {
      const chave = new Request('https://app-araraquara.africasplay.workers.dev/api/home');
      await caches.default.delete(chave);
      ctx.waitUntil(this.fetch(chave, env, ctx));
      return;
    }
    if (evento.cron === '*/10 * * * *') { ctx.waitUntil(enviarAvisos(env)); return; }
    if (env.ARQ) await env.ARQ.delete('moviecom');
    let base = {}; try { base = await (await env.ASSETS.fetch(new Request('https://app-araraquara.africasplay.workers.dev/filmes.json'))).json(); } catch (e) {}
    ctx.waitUntil(filmesDoDia(env, base));
  },
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    const cors = { 'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json; charset=utf-8' };
    // inscrição do celular nos avisos: { token, temas, linhas }
    if (url.pathname === '/api/avisos' && req.method === 'POST' && env.ARQ) {
      try {
        const b = await req.json();
        if (/^Expo(nent)?PushToken\[[\w-]+\]$/.test(b.token || '')) {
          const v = { token: b.token, temas: (b.temas || []).filter((x) => typeof x === 'string').slice(0, 20), linhas: (b.linhas || []).map(String).slice(0, 30), d: new Date().toISOString().slice(0, 10) };
          if (b.sair) await env.ARQ.delete('tk:' + b.token); else await env.ARQ.put('tk:' + b.token, JSON.stringify(v), { metadata: v });
          return new Response('{"ok":true}', { headers: cors });
        }
      } catch (e) {}
      return new Response('{"ok":false}', { status: 400, headers: cors });
    }
    // Áudio da matéria (R2), com avanço/retrocesso (pedaços por Range)
    if (url.pathname.startsWith('/api/audio/') && env.AUDIO) {
      const chave = 'm/' + url.pathname.slice(11).replace(/[^a-z0-9-]/g, '') + '.mp3';
      const faixa = req.headers.get('range');
      const obj = await env.AUDIO.get(chave, faixa ? { range: req.headers } : {});
      if (!obj) return new Response('sem áudio', { status: 404 });
      const h = new Headers({ 'Content-Type': 'audio/mpeg', 'Accept-Ranges': 'bytes', 'Cache-Control': 'public, max-age=86400', 'Access-Control-Allow-Origin': '*' });
      if (faixa && obj.range) {
        const ini = obj.range.offset || 0; const tam = obj.range.length ?? obj.size - ini;
        h.set('Content-Range', `bytes ${ini}-${ini + tam - 1}/${obj.size}`); h.set('Content-Length', String(tam));
        return new Response(obj.body, { status: 206, headers: h });
      }
      h.set('Content-Length', String(obj.size));
      return new Response(obj.body, { headers: h });
    }
    if (url.pathname === '/api/filmes') {
      let base = {}; try { base = await (await env.ASSETS.fetch(new Request(url.origin + '/filmes.json'))).json(); } catch (e) {}
      if (url.searchParams.get('novo') && env.ARQ) await env.ARQ.delete('moviecom');
      if (url.searchParams.get('diag')) {
        const r1 = await fetch(MOVIECOM + '/cinema/araraquara-jaragua/', { headers: UA, redirect: 'manual' });
        const ck = (r1.headers.getSetCookie ? r1.headers.getSetCookie() : []).map((c) => c.split(';')[0]);
        const r2 = await fetch(MOVIECOM + '/cinema/araraquara-jaragua/em-cartaz/', { headers: { ...UA, Cookie: ck.join('; ') }, redirect: 'manual' });
        const tx = await r2.text(); const i = tx.indexOf('vendafilme');
        return new Response(JSON.stringify({ s1: r1.status, loc1: r1.headers.get('location'), ck, s2: r2.status, loc2: r2.headers.get('location'), tam: tx.length, achou: i, trecho: tx.slice(Math.max(0, i - 1500), i + 1500) || tx.slice(0, 1500) }, null, 1), { headers: cors });
      }
      return new Response(JSON.stringify(await filmesDoDia(env, base), null, 1), { headers: cors });
    }
    // foto do alerta: o celular pega pelo próprio site do app (o endereço original de algumas fontes não abre no celular)
    if (url.pathname === '/img') {
      const alvo = url.searchParams.get('u') || '';
      if (!/^https:\/\//.test(alvo)) return new Response('', { status: 400 });
      const r = await fetch(alvo, { headers: { 'User-Agent': 'Mozilla/5.0 (AppAraraquaraNews)' }, cf: { cacheTtl: 86400, cacheEverything: true } }).catch(() => null);
      if (!r || !r.ok) return new Response('', { status: 404 });
      const tipo = r.headers.get('content-type') || '';
      if (!tipo.startsWith('image/')) return new Response('', { status: 415 });
      return new Response(r.body, { headers: { 'Content-Type': tipo, 'Cache-Control': 'public, max-age=86400' } });
    }
    if (url.pathname === '/api/home') {
      const cache = caches.default;
      const chave = new Request(url.origin + '/api/home');
      let res = await cache.match(chave);
      if (res) return res;
      let extra = {};
      try { extra = await (await env.ASSETS.fetch(new Request(url.origin + '/conteudo.json'))).json(); } catch (e) {}
      // 01/01/2027 (regra do Washington): vídeo enviado vale até 3h da manhã do dia seguinte (Brasília); depois volta o vídeo normal
      if (extra.video && extra.video.ate && Date.now() > Date.parse(extra.video.ate)) extra.video = null;
      // enquanto o prazo do vídeo enviado não passa, ele fica no topo (vence a estreia da semana)
      if (extra.video && extra.video.ate) extra.video.fixo = true;
      // ônibus: tabela oficial da NovoCard (public/onibus.json, montada pelo robô app-an-onibus-ler.yml)
      try { const o = await (await env.ASSETS.fetch(new Request(url.origin + '/onibus.json'))).json(); if (o && o.linhas && o.linhas.length) extra.onibus = { avisos: [...(o.avisos || []), ...((extra.onibus || {}).avisos || []).filter(() => !(extra.onibus || {}).exemplo)], linhas: o.linhas, fonte: o.fonte }; } catch (e) {}
      let clima = null; try { clima = await tempo(); } catch (e) {}
      let lista = [], erro = null;
      const extrasDaSemana = new Set();
      try { lista = await noticias(); } catch (e) { erro = String(e.message || e); }
      const rssLista = lista.slice();  // só o que o site trouxe agora (sem a semana do robô)
      try {
        // o que veio do site tem prioridade; da semana do robô entra só o que o site já não trouxe (mesmo endereço ou mesmo título)
        const resumo = (n) => slug(n.resumo || '').slice(0, 60);
        const vistos = new Set(lista.flatMap((n) => [n.id, slug(n.titulo), resumo(n)]).filter(Boolean));
        const extras = [];
        for (const n of await semana()) {
          const chaves = [n.id, slug(n.titulo), resumo(n)].filter(Boolean);
          if (chaves.some((c) => vistos.has(c))) continue;
          chaves.forEach((c) => vistos.add(c)); extras.push(n); extrasDaSemana.add(n.id);
        }
        lista = [...lista, ...extras];
      } catch (e) {}
      // Matéria apagada do site sai do app: dentro da janela do RSS do site, o que não está nele não aparece (26/12).
      // Se o RSS falhar, não tira nada.
      const sitio = new Set(rssLista.map((n) => slug(n.titulo)));
      const datas = rssLista.map((n) => new Date(n.data).getTime()).filter((t) => !isNaN(t));
      const menorData = datas.length ? Math.min(...datas) : 0;
      try { lista = await arquivo(env, lista); } catch (e) {}
      // Sai do app o que não está mais no site e não veio da semana do robô (o arquivo guarda até 150; antes, a matéria antiga ficava para sempre).
      if (datas.length && !erro) lista = lista.filter((n) => { const t = new Date(n.data).getTime(); return sitio.has(slug(n.titulo)) || extrasDaSemana.has(n.id) || isNaN(t) || t < menorData; });
      // matérias que a redação mandou tirar do app (conteudo.json > ocultar)
      if (Array.isArray(extra.ocultar) && extra.ocultar.length) { const ocultas = new Set(extra.ocultar.map((t) => slug(t))); lista = lista.filter((n) => !ocultas.has(slug(n.titulo))); }
      // internacional: no app vai para Brasil e Mundo; no site continua em Cotidiano (conteudo.json > internacional)
      if (Array.isArray(extra.internacional) && extra.internacional.length) { const intl = new Set(extra.internacional.map((t) => slug(t))); lista = lista.map((n) => (intl.has(slug(n.titulo)) ? { ...n, categoria: 'mundo' } : n)); }
      lista = semRepetidas(lista);
      let audios = new Set();
      try { if (env.AUDIO) { const l = await env.AUDIO.list({ prefix: 'm/', limit: 1000 }); audios = new Set(l.objects.map((o) => o.key.slice(2, -4))); } } catch (e) {}
      lista = lista.map((n) => ({ ...n, credito: n.credito || (NOTAS.get(slug(n.titulo)) || {}).credito || '', peso: peso(n), chave: slug(n.titulo), audio: audios.has(slug(n.titulo)) ? '/api/audio/' + slug(n.titulo) : '' }));
      let filmes = {}; try { filmes = await (await env.ASSETS.fetch(new Request(url.origin + '/filmes.json'))).json(); } catch (e) {}
      try { filmes = await filmesDoDia(env, filmes); } catch (e) {}
      let trailers = []; try { trailers = ((await (await env.ASSETS.fetch(new Request(url.origin + '/trailers.json'))).json()).trailers) || []; } catch (e) {}
      let partidas = []; try { partidas = await jogos(); } catch (e) {}
      let camara = []; try { camara = await canal(CANAL_CAMARA); } catch (e) {}
      let insta = []; try { insta = await instagram(env); } catch (e) {}
      const videos = videosDasMaterias(lista.slice(0, 40));
      if (extra.video && extra.video.id && !videos.some((v) => v.id === extra.video.id)) videos.unshift({ id: extra.video.id, titulo: extra.video.titulo });
      res = new Response(JSON.stringify({ noticias: lista, video: extra.video || null, videos, instagram: insta, podcast: extra.podcast || [], filmes, trailers, jogos: partidas, camara, tempo: clima,
        onibus: extra.onibus || { linhas: [], avisos: [] }, atualizado: new Date().toISOString(), erro }), {
        headers: { ...cors, 'Cache-Control': 'public, max-age=120' } });
      if (!erro) ctx.waitUntil(cache.put(chave, res.clone()));
      return res;
    }
    return env.ASSETS.fetch(req);
  },
};
