// Mesa de postagem do TikTok do Áfricas Play (Cloudflare Worker, grátis).
// A tela fica em https://aplicativo.africas.com.br/tiktok/ e conversa com este Worker.
// Segredos (postos pelo robô tiktok.py ao publicar): CLIENT_KEY, CLIENT_SECRET, CHAVE.
// KV: chaves "tiktok:token" e "tiktok:fila:<id>". R2: vídeos em "tiktok/<id>.mp4" e fotos em "tiktok/fotos/<id>/<n>.jpg".
// As fotos são servidas em https://tiktok-africas.africasplay.workers.dev/foto/<id>/<n>.jpg (endereço verificado no TikTok).

const ORIGENS = ["https://aplicativo.africas.com.br", "https://www.africas.com.br", "https://africas.com.br"];
const REDIRECT = "https://aplicativo.africas.com.br/tiktok-retorno/";
const ESCOPOS = "user.info.basic,video.publish,video.upload";
const API = "https://open.tiktokapis.com";
const ASSINATURA_ARQ = "tiktokDLBbE3irXdN7WOpETwdlRS3l5J0hXAYg.txt";
const ASSINATURA_TXT = "tiktok-developers-site-verification=DLBbE3irXdN7WOpETwdlRS3l5J0hXAYg";

function cors(req) {
  const o = req.headers.get("Origin") || "";
  return {
    "Access-Control-Allow-Origin": ORIGENS.includes(o) ? o : ORIGENS[0],
    "Access-Control-Allow-Headers": "Content-Type, X-Chave",
    "Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS",
    "Vary": "Origin",
  };
}

function json(req, dados, status = 200) {
  return new Response(JSON.stringify(dados), {
    status, headers: { "Content-Type": "application/json; charset=utf-8", ...cors(req) },
  });
}

function autorizado(req, env, url) {
  const c = req.headers.get("X-Chave") || url.searchParams.get("k") || "";
  return env.CHAVE && c === env.CHAVE;
}

async function tiktok(caminho, token, corpo) {
  const r = await fetch(API + caminho, {
    method: "POST",
    headers: { "Authorization": "Bearer " + token, "Content-Type": "application/json; charset=UTF-8" },
    body: JSON.stringify(corpo || {}),
  });
  const d = await r.json().catch(() => ({}));
  return { status: r.status, ...d };
}

async function trocarToken(env, params) {
  const corpo = new URLSearchParams({ client_key: env.CLIENT_KEY, client_secret: env.CLIENT_SECRET, ...params });
  const r = await fetch(API + "/v2/oauth/token/", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded", "Cache-Control": "no-cache" },
    body: corpo.toString(),
  });
  const d = await r.json().catch(() => ({}));
  if (!d.access_token) throw new Error("TikTok recusou a chave: " + JSON.stringify(d).slice(0, 300));
  const agora = Date.now();
  const tok = {
    access_token: d.access_token, refresh_token: d.refresh_token, open_id: d.open_id, scope: d.scope,
    expira: agora + (d.expires_in || 86400) * 1000,
    refresh_expira: agora + (d.refresh_expires_in || 31536000) * 1000,
  };
  await env.KV.put("tiktok:token", JSON.stringify(tok));
  return tok;
}

async function token(env) {
  const bruto = await env.KV.get("tiktok:token");
  if (!bruto) return null;
  let tok = JSON.parse(bruto);
  if (Date.now() > tok.expira - 10 * 60 * 1000) {
    try {
      tok = await trocarToken(env, { grant_type: "refresh_token", refresh_token: tok.refresh_token });
    } catch (e) {
      // Ligação antiga (ex.: do Sandbox) que o TikTok não aceita mais: apaga para a mesa mostrar "Conectar" de novo.
      if (String(e.message).includes("invalid_grant")) { await env.KV.delete("tiktok:token"); return null; }
      throw e;
    }
  }
  return tok;
}

async function conta(env) {
  const tok = await token(env);
  if (!tok) return { conectado: false };
  const u = await fetch(API + "/v2/user/info/?fields=open_id,avatar_url,display_name", {
    headers: { "Authorization": "Bearer " + tok.access_token },
  }).then(r => r.json()).catch(() => ({}));
  const c = await tiktok("/v2/post/publish/creator_info/query/", tok.access_token, {});
  return {
    conectado: true,
    escopos: tok.scope,
    renovar_ate: new Date(tok.refresh_expira).toISOString().slice(0, 10),
    usuario: (u.data && u.data.user) || {},
    criador: c.data || {},
    erro_criador: c.error && c.error.code !== "ok" ? c.error : null,
  };
}

async function fila(env) {
  const lista = await env.KV.list({ prefix: "tiktok:fila:" });
  const itens = [];
  for (const k of lista.keys) {
    const v = await env.KV.get(k.name);
    if (v) itens.push(JSON.parse(v));
  }
  itens.sort((a, b) => (b.criado || "").localeCompare(a.criado || ""));
  return itens;
}

async function enfileirar(req, env) {
  // Vem do robô (GitHub): multipart com "video" (mp4), "titulo" e "origem".
  const form = await req.formData();
  const id = (form.get("id") || crypto.randomUUID().slice(0, 8)).toString().replace(/[^a-zA-Z0-9_-]/g, "").slice(0, 80);
  // O mesmo vídeo nunca entra duas vezes (nem depois de publicado ou tirado da fila).
  if (form.get("id") && await env.KV.get("tiktok:visto:" + id)) return { id, repetido: true };
  // 16/12/2026: post de FOTOS (matérias do carrossel). Campos "foto0", "foto1"... (jpg).
  if (form.get("foto0")) {
    let n = 0;
    for (; n < 35 && form.get("foto" + n); n++) {
      const f = form.get("foto" + n);
      await env.R2.put("tiktok/fotos/" + id + "/" + n + ".jpg", await f.arrayBuffer(), { httpMetadata: { contentType: "image/jpeg" } });
    }
    const item = {
      id, tipo: "fotos", fotos: n, titulo: (form.get("titulo") || "").toString().slice(0, 90),
      descricao: (form.get("descricao") || "").toString().slice(0, 4000),
      origem: (form.get("origem") || "").toString(), criado: new Date().toISOString(), estado: "na_fila",
    };
    await env.KV.put("tiktok:fila:" + id, JSON.stringify(item));
    await env.KV.put("tiktok:visto:" + id, item.criado);
    return item;
  }
  const arq = form.get("video");
  if (!arq || typeof arq === "string") throw new Error("faltou o vídeo");
  const dados = await arq.arrayBuffer();
  await env.R2.put("tiktok/" + id + ".mp4", dados, { httpMetadata: { contentType: "video/mp4" } });
  const item = {
    id, titulo: (form.get("titulo") || "").toString().slice(0, 2200),
    origem: (form.get("origem") || "").toString(), tamanho: dados.byteLength,
    duracao: Number(form.get("duracao") || 0), criado: new Date().toISOString(), estado: "na_fila",
  };
  await env.KV.put("tiktok:fila:" + id, JSON.stringify(item));
  await env.KV.put("tiktok:visto:" + id, item.criado);
  return item;
}

async function publicar(req, env) {
  const p = await req.json();
  const bruto = await env.KV.get("tiktok:fila:" + p.id);
  if (!bruto) throw new Error("vídeo não está na fila");
  const item = JSON.parse(bruto);
  if (!p.privacy_level && p.modo !== "rascunho") throw new Error("escolha quem pode ver");
  if (p.brand_content_toggle && p.privacy_level === "SELF_ONLY") throw new Error("conteúdo de marca não pode ser privado");
  const tok = await token(env);
  if (!tok) throw new Error("TikTok não conectado");
  if (item.tipo === "fotos") return await publicarFotos(env, tok, item, p);
  const obj = await env.R2.get("tiktok/" + item.id + ".mp4");
  if (!obj) throw new Error("arquivo do vídeo não encontrado");
  const rascunho = p.modo === "rascunho";   // 16/12/2026: sem a auditoria do Direct Post, vai para a caixa do app
  const video = await obj.arrayBuffer();
  const tamanho = video.byteLength;
  const LIMITE = 64 * 1024 * 1024;
  const pedaco = tamanho <= LIMITE ? tamanho : 10 * 1024 * 1024;
  const total = tamanho <= LIMITE ? 1 : Math.floor(tamanho / pedaco);
  const ini = rascunho ? await tiktok("/v2/post/publish/inbox/video/init/", tok.access_token, {
    source_info: { source: "FILE_UPLOAD", video_size: tamanho, chunk_size: pedaco, total_chunk_count: total },
  }) : await tiktok("/v2/post/publish/video/init/", tok.access_token, {
    post_info: {
      title: (p.titulo || item.titulo || "").slice(0, 2200),
      privacy_level: p.privacy_level,
      disable_comment: !!p.disable_comment, disable_duet: !!p.disable_duet, disable_stitch: !!p.disable_stitch,
      brand_content_toggle: !!p.brand_content_toggle, brand_organic_toggle: !!p.brand_organic_toggle,
    },
    source_info: { source: "FILE_UPLOAD", video_size: tamanho, chunk_size: pedaco, total_chunk_count: total },
  });
  if (!ini.data || !ini.data.upload_url) throw new Error("TikTok recusou o envio: " + JSON.stringify(ini.error || ini).slice(0, 300));
  for (let i = 0; i < total; i++) {
    const de = i * pedaco;
    const ate = i === total - 1 ? tamanho : de + pedaco;
    const r = await fetch(ini.data.upload_url, {
      method: "PUT",
      headers: { "Content-Type": "video/mp4", "Content-Range": `bytes ${de}-${ate - 1}/${tamanho}` },
      body: video.slice(de, ate),
    });
    if (r.status >= 300) throw new Error("falha ao subir o vídeo (parte " + (i + 1) + "): " + r.status);
  }
  item.estado = "enviado";
  item.modo = rascunho ? "rascunho" : "direto";
  item.publish_id = ini.data.publish_id;
  item.enviado = new Date().toISOString();
  item.escolhas = { privacy_level: p.privacy_level, disable_comment: !!p.disable_comment, disable_duet: !!p.disable_duet,
                    disable_stitch: !!p.disable_stitch, brand_content_toggle: !!p.brand_content_toggle,
                    brand_organic_toggle: !!p.brand_organic_toggle };
  await env.KV.put("tiktok:fila:" + item.id, JSON.stringify(item));
  return item;
}

async function publicarFotos(env, tok, item, p) {
  // O TikTok só aceita fotos por endereço (PULL_FROM_URL) de domínio verificado: africas.com.br.
  const base = (env.FOTO_BASE || "https://tiktok-africas.africasplay.workers.dev/foto/") + item.id + "/";
  const fotos = [];
  for (let n = 0; n < item.fotos; n++) fotos.push(base + n + ".jpg");
  const rascunho = p.modo === "rascunho";
  const info = { title: (p.titulo || item.titulo || "").slice(0, 90),
                 description: (p.descricao || item.descricao || "").slice(0, 4000) };
  if (!rascunho) Object.assign(info, {
      privacy_level: p.privacy_level, disable_comment: !!p.disable_comment, auto_add_music: true,
      brand_content_toggle: !!p.brand_content_toggle, brand_organic_toggle: !!p.brand_organic_toggle });
  const ini = await tiktok("/v2/post/publish/content/init/", tok.access_token, {
    post_info: info,
    source_info: { source: "PULL_FROM_URL", photo_cover_index: 0, photo_images: fotos },
    post_mode: rascunho ? "MEDIA_UPLOAD" : "DIRECT_POST", media_type: "PHOTO",
  });
  if (!ini.data || !ini.data.publish_id) throw new Error("TikTok recusou as fotos: " + JSON.stringify(ini.error || ini).slice(0, 300));
  item.estado = "enviado";
  item.modo = rascunho ? "rascunho" : "direto";
  item.publish_id = ini.data.publish_id;
  item.enviado = new Date().toISOString();
  item.escolhas = { privacy_level: p.privacy_level, disable_comment: !!p.disable_comment };
  await env.KV.put("tiktok:fila:" + item.id, JSON.stringify(item));
  return item;
}

async function apagarArquivos(env, item) {
  if (item.tipo === "fotos") {
    for (let n = 0; n < (item.fotos || 0); n++) await env.R2.delete("tiktok/fotos/" + item.id + "/" + n + ".jpg");
  } else {
    await env.R2.delete("tiktok/" + item.id + ".mp4");
  }
}

async function situacao(env, id) {
  const bruto = await env.KV.get("tiktok:fila:" + id);
  if (!bruto) throw new Error("não encontrado");
  const item = JSON.parse(bruto);
  if (!item.publish_id) return item;
  const antes = JSON.stringify(item);
  const tok = await token(env);
  const s = await tiktok("/v2/post/publish/status/fetch/", tok.access_token, { publish_id: item.publish_id });
  item.status_tiktok = (s.data && s.data.status) || (s.error && s.error.code) || "";
  if (s.data && s.data.fail_reason) item.motivo = s.data.fail_reason;
  if (item.status_tiktok === "PUBLISH_COMPLETE") {
    item.estado = "publicado";
    await apagarArquivos(env, item);  // não guardar vídeo nem foto já publicados
  } else if (item.status_tiktok === "SEND_TO_USER_INBOX") {
    item.estado = "rascunho_no_app";   // está na caixa de entrada do TikTok; Washington toca em Publicar
    await apagarArquivos(env, item);
  } else if (item.status_tiktok === "FAILED") item.estado = "falhou";
  // só grava quando a situação mudou (o robô consulta a cada 15 min; economiza as gravações grátis do KV)
  const depois = JSON.stringify(item);
  if (depois !== antes) await env.KV.put("tiktok:fila:" + item.id, depois);
  return item;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const c = url.pathname;
    if (req.method === "OPTIONS") return new Response(null, { headers: cors(req) });
    try {
      if (c === "/" ) return Response.redirect("https://aplicativo.africas.com.br/tiktok/", 302);
      // Assinatura do TikTok (URL prefix verificado em 16/12/2026): prova que /foto/ é nosso.
      if (c === "/foto/" + ASSINATURA_ARQ) return new Response(ASSINATURA_TXT, { headers: { "Content-Type": "text/plain" } });
      if (c.startsWith("/foto/") && req.method === "GET") {
        const partes = c.split("/");   // /foto/<id>/<n>.jpg
        const obj = await env.R2.get("tiktok/fotos/" + partes[2] + "/" + (partes[3] || "").replace(/[^0-9]/g, "") + ".jpg");
        if (!obj) return new Response("sem foto", { status: 404 });
        return new Response(obj.body, { headers: { "Content-Type": "image/jpeg", "Cache-Control": "public, max-age=86400" } });
      }
      if (c === "/api/config") {
        return json(req, { client_key: env.CLIENT_KEY, redirect_uri: REDIRECT, escopos: ESCOPOS });
      }
      if (!autorizado(req, env, url)) return json(req, { erro: "acesso negado" }, 401);
      if (c === "/api/conectar" && req.method === "POST") {
        const p = await req.json();
        const tok = await trocarToken(env, { code: decodeURIComponent(p.code || ""), grant_type: "authorization_code", redirect_uri: REDIRECT });
        return json(req, { ok: true, open_id: tok.open_id, escopos: tok.scope });
      }
      if (c === "/api/desconectar" && req.method === "POST") {
        const tok = await token(env);
        if (tok) {
          await fetch(API + "/v2/oauth/revoke/", { method: "POST",
            headers: { "Content-Type": "application/x-www-form-urlencoded" },
            body: new URLSearchParams({ client_key: env.CLIENT_KEY, client_secret: env.CLIENT_SECRET, token: tok.access_token }).toString() });
        }
        await env.KV.delete("tiktok:token");
        return json(req, { ok: true });
      }
      if (c === "/api/conta") return json(req, await conta(env));
      if (c === "/api/fila" && req.method === "GET") return json(req, { itens: await fila(env) });
      if (c === "/api/fila" && req.method === "POST") return json(req, await enfileirar(req, env));
      if (c.startsWith("/api/fila/") && req.method === "DELETE") {
        const id = c.split("/").pop();
        const bruto = await env.KV.get("tiktok:fila:" + id);
        await env.KV.delete("tiktok:fila:" + id);
        await apagarArquivos(env, bruto ? JSON.parse(bruto) : { id });
        return json(req, { ok: true });
      }
      if (c.startsWith("/api/video/")) {
        const id = c.split("/").pop().replace(".mp4", "");
        const obj = await env.R2.get("tiktok/" + id + ".mp4");
        if (!obj) return json(req, { erro: "sem vídeo" }, 404);
        return new Response(obj.body, { headers: { "Content-Type": "video/mp4", ...cors(req) } });
      }
      if (c === "/api/publicar" && req.method === "POST") return json(req, await publicar(req, env));
      if (c.startsWith("/api/status/")) return json(req, await situacao(env, c.split("/").pop()));
      return json(req, { erro: "não encontrado" }, 404);
    } catch (e) {
      return json(req, { erro: String(e.message || e) }, 400);
    }
  },
};
