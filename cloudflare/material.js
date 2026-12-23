// Envio de material da rua (página "Washington — Enviar material").
// Versão 1 (23/12/2026). Roda no Cloudflare Workers (grátis). Sem Gmail.
//   POST /arquivo        -> corpo = foto ou vídeo (bruto); cabeçalhos: content-type, x-nome. Grava no R2.
//   GET  /m/<chave>      -> devolve o arquivo do R2 (prévia na página).
//   POST /pedido         -> JSON com destino, conta, formato, texto, legenda, frase e chaves dos arquivos. Entra na fila KV.
//   GET  /estado?ids=..  -> situação de cada pedido (o robô grava em KV s:<id>).
// Fila: KV m:<id> (pedido, lido e apagado pelo robô depois de publicar) e s:<id> (situação).
// Proteção: toda chamada precisa da chave (cabeçalho x-chave, ou ?k= nas imagens). A chave é o segredo MATERIAL_CHAVE.
// O robô ao_vivo.py lê a fila pelo Cloudflare (CLOUDFLARE_API_TOKEN) e publica.

const CABEC = {
  "access-control-allow-origin": "*",
  "access-control-allow-methods": "GET, POST, OPTIONS",
  "access-control-allow-headers": "content-type, x-nome, x-chave",
};
const LIMITE_ARQUIVO = 100 * 1048576;
const TIPOS_CONTA = ["africas", "araraquara", "pessoal"];

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: { ...CABEC, "content-type": "application/json; charset=utf-8" } });
}

function aleatorio() {
  const b = new Uint8Array(8);
  crypto.getRandomValues(b);
  return Array.from(b, (x) => x.toString(16).padStart(2, "0")).join("");
}

function extensao(tipo, nome) {
  const m = String(nome || "").toLowerCase().match(/\.([a-z0-9]{2,5})$/);
  if (m) return m[1];
  if (tipo === "image/png") return "png";
  if (tipo === "image/jpeg") return "jpg";
  if (tipo === "video/quicktime") return "mov";
  if (tipo === "video/mp4") return "mp4";
  return "bin";
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") return new Response(null, { headers: CABEC });
    // Chave de acesso (segredo MATERIAL_CHAVE no GitHub, gravado aqui no deploy). Na imagem, vai como ?k=.
    const chave = request.headers.get("x-chave") || url.searchParams.get("k") || "";
    if (!env.CHAVE || chave !== env.CHAVE) return json({ ok: false, erro: "chave inválida" }, 403);

    if (request.method === "GET" && url.pathname.startsWith("/m/")) {
      const chave = decodeURIComponent(url.pathname.slice(3));
      const o = await env.R2.get(chave);
      if (!o) return new Response("", { status: 404, headers: CABEC });
      return new Response(o.body, { headers: { ...CABEC, "content-type": o.httpMetadata?.contentType || "application/octet-stream", "cache-control": "private, max-age=3600" } });
    }

    if (request.method === "POST" && url.pathname === "/arquivo") {
      const tipo = request.headers.get("content-type") || "";
      if (!/^(image|video)\//.test(tipo)) return json({ ok: false, erro: "Só foto ou vídeo." }, 400);
      const tamanho = Number(request.headers.get("content-length") || 0);
      if (tamanho > LIMITE_ARQUIVO) return json({ ok: false, erro: "Arquivo maior que 100 MB." }, 400);
      const nome = decodeURIComponent(request.headers.get("x-nome") || "");
      const chave = `material/${Date.now()}-${aleatorio()}.${extensao(tipo, nome)}`;
      await env.R2.put(chave, request.body, { httpMetadata: { contentType: tipo }, customMetadata: { nome: nome.slice(0, 120) } });
      return json({ ok: true, chave, url: `${url.origin}/m/${encodeURIComponent(chave)}`, tipo });
    }

    if (request.method === "POST" && url.pathname === "/pedido") {
      let p;
      try { p = await request.json(); } catch (e) { return json({ ok: false, erro: "pedido inválido" }, 400); }
      if (!TIPOS_CONTA.includes(p.conta)) return json({ ok: false, erro: "conta inválida" }, 400);
      if (!Array.isArray(p.chaves) || !p.chaves.length) return json({ ok: false, erro: "sem arquivo" }, 400);
      if (!p.chaves.every((c) => typeof c === "string" && c.startsWith("material/"))) return json({ ok: false, erro: "arquivo inválido" }, 400);
      const id = `${Date.now()}-${aleatorio()}`;
      const pedido = {
        id, criado: new Date().toISOString(), destino: String(p.destino || "").slice(0, 80), conta: p.conta,
        formato: String(p.formato || "post").slice(0, 20), frase: String(p.frase || "").slice(0, 200),
        legenda: String(p.legenda || "").slice(0, 2200), texto: String(p.texto || "").slice(0, 2000), chaves: p.chaves.slice(0, 10),
      };
      await env.KV.put(`m:${id}`, JSON.stringify(pedido));
      await env.KV.put(`s:${id}`, JSON.stringify({ status: "novo", atualizado: pedido.criado }));
      return json({ ok: true, id });
    }

    if (request.method === "GET" && url.pathname === "/estado") {
      const ids = (url.searchParams.get("ids") || "").split(",").filter((x) => /^[\d]+-[a-f0-9]+$/.test(x)).slice(0, 100);
      const saida = {};
      for (const id of ids) {
        const s = await env.KV.get(`s:${id}`, "json");
        if (s) saida[id] = s;
      }
      return json({ ok: true, estado: saida });
    }

    return json({ ok: false, erro: "rota inexistente" }, 404);
  },
};
