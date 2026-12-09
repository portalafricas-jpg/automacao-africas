// Formulário das assessorias do Áfricas Play.
// Versão 3 (09/12/2026, pedidos do Washington): página única com a matéria, as redes, o collab (com ou sem a assessoria),
// fotos (0 ou no mínimo 4; 8 ou mais viram vídeo no YouTube), vídeos brutos em pé e deitados, e áudios explicativos.
// Roda no Cloudflare Workers (grátis). Onde fica cada coisa:
//   KV  p:<token>              -> dados da página, gravados pelo robô (nome, assessoria, e-mail, matéria, link, artista, redes)
//   KV  r:<data>:<token>       -> respostas, lidas e apagadas pelo robô
//   R2  fotos/<token>/...      -> fotos (com quem aparece e crédito nos metadados)
//   R2  videos/<token>/...     -> vídeos brutos (em pé ou deitado), enviados em partes
//   R2  audios/N.mp3           -> áudios explicativos (voz do Radar)
// O robô publica este arquivo pelo GitHub (cloudflare_publicar.py).

const CORES = `:root{--fundo:#0e0e0e;--cartao:#1a1a1a;--amarelo:#ffcc00;--vermelho:#dc1e26;--verde:#2fbf71;--texto:#fff;--cinza:#c8c8c8;--linha:#333}
*{box-sizing:border-box}body{margin:0;background:var(--fundo);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--texto)}
.pag{max-width:460px;margin:0 auto}.topo{padding:18px 20px 14px;border-bottom:3px solid var(--vermelho)}
.marca{font-weight:900;font-size:20px;letter-spacing:.06em}.marca span{color:var(--amarelo)}.sub{color:var(--cinza);font-size:12px;margin-top:2px}
.corpo{padding:20px}h1{font-size:21px;margin:0 0 8px;line-height:1.25}h2{font-size:16px;margin:22px 0 6px}p{color:var(--cinza);font-size:14px;line-height:1.5;margin:0 0 14px}
label.t{display:block;font-weight:700;font-size:14px;margin:18px 0 6px}.dica{font-weight:400;color:var(--cinza);font-size:12px;display:block;margin-top:2px}
.campo{display:flex;align-items:center;background:var(--cartao);border:1px solid var(--linha);border-radius:10px;margin-top:8px}
.campo b{color:var(--amarelo);padding:0 4px 0 12px;font-size:16px}.campo input{flex:1;background:transparent;border:0;color:var(--texto);font-size:16px;padding:13px 12px 13px 2px;outline:none;min-width:0}
.texto{width:100%;background:var(--cartao);border:1px solid var(--linha);border-radius:10px;color:var(--texto);font-size:15px;padding:11px 12px;outline:none;margin-top:6px}
.conta{font-size:12px;color:var(--cinza);margin-top:8px}.autoriza{display:flex;gap:10px;align-items:flex-start;font-size:13px;color:var(--cinza);margin-top:18px;line-height:1.45}
.autoriza input{width:18px;height:18px;margin-top:2px;accent-color:var(--amarelo);flex:none}
.botao{display:block;width:100%;background:var(--amarelo);color:#000;font-weight:800;font-size:16px;text-align:center;border:0;border-radius:12px;padding:15px;margin-top:20px;cursor:pointer;text-decoration:none}
.botao.sec{background:transparent;color:var(--amarelo);border:2px solid var(--amarelo)}.botao:disabled{opacity:.5;cursor:wait}
.links{display:flex;flex-direction:column;gap:10px;margin-top:18px;text-align:center}.links a{color:var(--cinza);font-size:13px}
.rodape{border-top:1px solid var(--linha);padding:14px 20px 18px;font-size:12px;color:var(--cinza);line-height:1.5}
.ok{width:64px;height:64px;border-radius:50%;background:var(--amarelo);color:#000;font-size:34px;font-weight:900;display:flex;align-items:center;justify-content:center;margin:6px 0 16px}
.lista{background:var(--cartao);border-radius:10px;padding:12px 14px;font-size:14px;margin-bottom:14px}.lista div{padding:4px 0}.lista b{color:var(--amarelo)}
.erro{background:#3a1012;border:1px solid var(--vermelho);border-radius:10px;padding:10px 12px;font-size:14px;margin-bottom:12px}
.status{background:var(--cartao);border:1px solid var(--linha);border-radius:12px;padding:14px;margin:4px 0 16px}
.status .lin{display:flex;gap:10px;align-items:flex-start;font-size:14px;padding:5px 0;line-height:1.4}.status .lin i{font-style:normal;flex:none}
.status .tit{font-weight:800}.status a.ver{display:inline-block;margin-top:6px;color:#000;background:var(--amarelo);font-weight:800;font-size:13px;padding:7px 12px;border-radius:8px;text-decoration:none}
.redes{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}
.rede{display:flex;align-items:center;gap:10px;background:var(--cartao);border:1px solid var(--linha);border-radius:10px;padding:12px;font-size:14px;font-weight:700;cursor:pointer}
.rede input{width:18px;height:18px;accent-color:var(--amarelo);flex:none}.rede small{display:block;font-weight:400;color:var(--cinza);font-size:11px}
.simnao{display:flex;gap:8px;margin-top:8px}.simnao label{flex:1;display:flex;gap:8px;align-items:center;justify-content:center;background:var(--cartao);border:1px solid var(--linha);border-radius:10px;padding:12px;font-weight:700;cursor:pointer}
.simnao input{accent-color:var(--amarelo)}#collab-campos{display:none}
.tela-app{margin:18px auto 6px;width:210px;border:6px solid #2b2b2b;border-radius:28px;background:#000;padding:10px 8px 14px;box-shadow:0 8px 24px rgba(0,0,0,.5)}
.tela-app .notch{width:60px;height:6px;background:#2b2b2b;border-radius:6px;margin:0 auto 8px}
.tela-app .cab{display:flex;justify-content:flex-start;gap:4px;font-weight:900;font-size:11px;letter-spacing:.05em;padding:0 4px 6px;border-bottom:2px solid var(--vermelho)}.tela-app .cab span{color:var(--amarelo)}
.card{background:#151515;border-radius:10px;margin-top:8px;overflow:hidden}.card .img{height:84px;background:linear-gradient(135deg,#3a2a00,#ffcc00 55%,#dc1e26);position:relative}
.card .img::after{content:"CULTURA";position:absolute;left:6px;top:6px;background:var(--vermelho);color:#fff;font-size:8px;font-weight:800;padding:2px 5px;border-radius:3px}
.card .tt{font-size:11px;font-weight:800;padding:7px 8px 4px;line-height:1.3}.chips{display:flex;flex-wrap:wrap;gap:4px;padding:2px 8px 8px}
.chip{font-size:9px;background:#262626;color:var(--amarelo);border:1px solid #444;border-radius:20px;padding:2px 6px}.linha-cinza{height:6px;background:#222;border-radius:4px;margin:6px 8px}
.legenda-ilu{text-align:center;font-size:12px;color:var(--cinza);margin:4px 0 6px}
.caminho{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:16px 0 4px;position:relative}
.passo{text-align:center;font-size:11px;color:var(--cinza);line-height:1.3}.passo b{display:block;color:var(--texto);font-size:11px}
.passo .ic{position:relative;z-index:1;width:46px;height:46px;margin:0 auto 6px;border-radius:14px;background:var(--cartao);border:1px solid var(--linha);display:flex;align-items:center;justify-content:center}
.passo .ic svg{width:24px;height:24px;stroke:var(--amarelo);fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.seta{position:absolute;top:22px;left:12%;right:12%;height:2px;background:repeating-linear-gradient(90deg,var(--amarelo) 0 6px,transparent 6px 12px);z-index:0}
.lojas{display:flex;gap:10px;justify-content:center;margin:14px 0 6px;flex-wrap:wrap}
.loja{display:flex;align-items:center;gap:8px;background:#000;border:1px solid #777;border-radius:10px;padding:7px 12px;color:#fff;text-decoration:none;min-width:140px}
.loja .sim{font-size:18px;line-height:1}.loja small{display:block;font-size:9px;color:#ccc}.loja strong{display:block;font-size:14px}
.sep{height:1px;background:var(--linha);margin:20px 0 4px}
.galeria{display:flex;flex-direction:column;gap:10px;margin-top:12px}
.fotoitem{display:flex;gap:10px;background:var(--cartao);border:1px solid var(--linha);border-radius:10px;padding:10px}
.fotoitem img{width:84px;height:84px;object-fit:cover;border-radius:8px;flex:none}.fotoitem .cs{flex:1;min-width:0}
.fotoitem .texto{margin-top:4px;font-size:14px;padding:9px 10px}.fotoitem .aviso{font-size:12px;color:#ff8a8a;margin-top:4px}
.fotoitem .st{font-size:12px;color:var(--cinza);margin-top:4px}.fotoitem.ruim{border-color:var(--vermelho)}
.escolher{display:block;border:2px dashed #555;border-radius:12px;padding:22px 14px;text-align:center;color:var(--cinza);font-size:14px;cursor:pointer;margin-top:10px}
.escolher b{display:block;color:var(--amarelo);font-size:16px;margin-bottom:4px}.escolher input{display:none}
.usos{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0 4px}.uso{background:var(--cartao);border:1px solid var(--linha);border-radius:10px;padding:10px 8px;text-align:center;font-size:11px;color:var(--cinza);line-height:1.3}
.uso b{display:block;color:var(--texto);font-size:12px;margin-bottom:2px}
.secao{border-top:1px solid var(--linha);margin-top:24px;padding-top:6px}.secao>h2{display:flex;align-items:center;gap:8px;margin-top:16px}
.secao>h2 .n{width:24px;height:24px;border-radius:50%;background:var(--amarelo);color:#000;font-size:13px;display:inline-flex;align-items:center;justify-content:center;flex:none}
.ouvir{display:inline-flex;align-items:center;gap:6px;background:#262626;border:1px solid #444;color:var(--amarelo);font-size:12px;font-weight:700;border-radius:20px;padding:5px 10px;cursor:pointer;margin:2px 0 8px}
.regra{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0}.regra div{background:var(--cartao);border:1px solid var(--linha);border-radius:10px;padding:10px;font-size:12px;color:var(--cinza);line-height:1.35}
.regra b{display:block;color:var(--amarelo);font-size:20px}.regra strong{color:#fff}
.contador{font-size:13px;font-weight:700;margin-top:8px}.contador.ok{color:var(--verde)}.contador.falta{color:#ff8a8a}
.vids{display:grid;grid-template-columns:1fr 1fr;gap:8px}.vid{background:var(--cartao);border:2px dashed #555;border-radius:12px;padding:14px 8px;text-align:center;cursor:pointer;font-size:12px;color:var(--cinza)}
.vid b{display:block;color:var(--amarelo);font-size:14px;margin:6px 0 2px}.vid input{display:none}.vid .cel{margin:0 auto;border:3px solid var(--amarelo);border-radius:6px}
.vid .pe{width:22px;height:38px}.vid .deit{width:44px;height:24px;margin-top:7px;margin-bottom:7px}
.vlista{margin-top:8px;font-size:13px}.vlista div{background:var(--cartao);border-radius:8px;padding:8px 10px;margin-top:6px;display:flex;justify-content:space-between;gap:8px}
.barra{height:6px;background:#2a2a2a;border-radius:4px;overflow:hidden;margin-top:10px;display:none}.barra i{display:block;height:100%;width:0;background:var(--amarelo)}
@media (min-width:900px){
  .pag{max-width:1040px}.topo{padding:22px 32px 16px}.corpo{display:grid;grid-template-columns:1fr 1fr;gap:48px;padding:32px;align-items:start}
  .corpo.uma{display:block;max-width:560px;margin:0 auto}.esq{position:sticky;top:24px}h1{font-size:26px}.tela-app{width:240px}.rodape{padding:16px 32px 22px}
}`;

const RODAPE = `<div class="rodape">Dúvidas: redacao@africas.com.br ou WhatsApp (11) 95606-0503.</div>`;
// Ícones simples em linha (sem logos de marca, sem fotos), aprovados em 27/11/2026
const IC = {
  site: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/></svg>',
  app: '<svg viewBox="0 0 24 24"><rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M10.5 18.5h3"/></svg>',
  collab: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M16 8v5a3 3 0 0 0 5 0v-1a9 9 0 1 0-3.5 7.1"/></svg>',
  video: '<svg viewBox="0 0 24 24"><rect x="2.5" y="5" width="19" height="14" rx="3"/><path d="M10 9.5v5l4.5-2.5z"/></svg>',
};
const CAMINHO = `<div class="caminho"><div class="seta"></div>
<div class="passo"><div class="ic">${IC.site}</div><b>Site</b>a matéria no ar</div>
<div class="passo"><div class="ic">${IC.app}</div><b>App</b>notificação no celular</div>
<div class="passo"><div class="ic">${IC.collab}</div><b>Instagram</b>com o seu @ junto</div>
<div class="passo"><div class="ic">${IC.video}</div><b>Facebook e YouTube</b>vídeos e posts</div></div>`;
const LOJAS = `<div class="sep"></div><p style="margin-top:14px"><b style="color:#fff">Acompanhe pelo app Áfricas Play</b><br>As matérias de vocês chegam primeiro por lá.</p>
<div class="lojas"><a class="loja" href="https://apps.apple.com/br/app/%C3%A1fricas-play/id6448585492"><span><small>Baixar na</small><strong>App Store</strong></span></a>
<a class="loja" href="https://play.google.com/store/apps/details?id=br.com.app.gpu2633271.gpuc8cfd42c63ec76c640904e227254c57c"><span class="sim">▶</span><span><small>Disponível no</small><strong>Google Play</strong></span></a></div>`;
function ilustracao() {
  return `<div class="tela-app"><div class="notch"></div><div class="cab">ÁFRICAS <span>PLAY</span></div>
<div class="card"><div class="img"></div><div class="tt">Título da matéria da sua assessoria</div>
<div class="chips"><span class="chip">Collab: @suaassessoria</span><span class="chip">@artista</span></div></div>
<div class="linha-cinza"></div><div class="linha-cinza" style="width:60%"></div></div>
<div class="legenda-ilu">Assim a sua matéria aparece: no app e nas redes, com o seu @ junto.</div>`;
}

// Redes que o robô já publica sozinho. TikTok e LinkedIn entram quando forem liberados.
const REDES = {
  instagram: ["Instagram", "carrossel e Reels"],
  facebook: ["Facebook", "post na página"],
  threads: ["Threads", "post com o link"],
  youtube: ["YouTube", "Shorts e vídeos"],
};
const CANAL = "https://www.youtube.com/@Africasplay";
const ARROBA = /^[a-z0-9_](?:[a-z0-9_.]{0,28}[a-z0-9_])?$/;
const MIN_FOTOS = 4, FOTOS_VIDEO = 8, MAX_FOTOS = 20, MAX_MB_FOTO = 10;
const MAX_VIDEOS = 6, MAX_GB_VIDEO = 2, PARTE_MB = 50;

function esc(t) {
  return String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function pagina(corpo, rodape = RODAPE, uma = false) {
  return new Response(
    `<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Áfricas Play · Parceria Multimídia Preta</title><style>${CORES}</style></head>
<body><div class="pag"><div class="topo"><div class="marca">ÁFRICAS <span>PLAY</span></div><div class="sub">Parceria Multimídia Preta</div></div>
<div class="corpo${uma ? " uma" : ""}">${corpo}</div>${rodape}</div></body></html>`,
    { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } }
  );
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json; charset=utf-8" } });
}

function limpar(h) {
  h = String(h || "").trim().toLowerCase();
  const m = h.match(/instagram\.com\/([a-z0-9_.]+)/);
  if (m) h = m[1];
  return h.replace(/^@+/, "").replace(/\/+$/, "").trim();
}

function ouvir(n) {
  return `<button type="button" class="ouvir" data-audio="/audio/${n}.mp3">▶ Ouça a explicação</button>`;
}

function statusMateria(d, redesOk = "") {
  // 09/12/2026: página de pedido de fotos (texto 5): a matéria ainda não está no site; entra quando as fotos chegarem.
  if (d.pedido === "fotos" && !d.link) {
    return `<div class="status">
<div class="lin"><i>${redesOk ? "✅" : "⏳"}</i><div><span class="tit">${redesOk ? "Fotos recebidas" : "Sua matéria entra no site assim que as fotos chegarem"}</span>${d.materia ? `<br>"${esc(d.materia)}"` : ""}</div></div>
<div class="lin"><i>${redesOk ? "✅" : "⏳"}</i><div><span class="tit">Nas redes:</span> ${redesOk || "falta você escolher abaixo"}</div></div></div>`;
  }
  const ver = d.link ? `<br><a class="ver" href="${esc(d.link)}" target="_blank" rel="noopener">Ver a matéria</a>` : "";
  return `<div class="status">
<div class="lin"><i>✅</i><div><span class="tit">Sua matéria já está no site</span>${d.materia ? `<br>"${esc(d.materia)}"` : ""}${ver}</div></div>
<div class="lin"><i>${redesOk ? "✅" : "⏳"}</i><div><span class="tit">Nas redes:</span> ${redesOk || "falta você escolher abaixo"}</div></div></div>`;
}

// Bloco "O pedido para vocês" (09/12/2026): o e-mail só desperta a curiosidade; o roteiro ou as perguntas ficam aqui.
function pedidoBloco(d) {
  const quem = esc(d.artista || "o artista");
  if (d.pedido === "fotos") {
    return `<div class="secao pedido"><h2><span class="n">★</span>O pedido para vocês: fotos de ${quem}</h2>
<p>A pauta foi aprovada pela nossa redação. Para a matéria ir ao ar no site e no app Áfricas Play, só falta uma coisa: <b>fotos reais</b> de ${quem}.</p>
<div class="conta">📸 <b>No mínimo ${MIN_FOTOS} fotos</b>, mais abaixo, no campo de fotos.<br>👤 Em cada foto, diga <b>quem aparece</b>.<br>©️ Informe o <b>crédito</b> (nome do fotógrafo ou de quem cedeu).</div>
<p>Assim que as fotos chegarem, a matéria vai ao ar. Por e-mail não precisa.</p></div>`;
  }
  if (d.pedido === "convite") {
    return `<div class="secao pedido"><h2><span class="n">★</span>O pedido para vocês: vídeo-convite</h2>${ouvir(5)}
<p>Um vídeo curtinho, com o celular <b>em pé</b>, de ${quem} chamando o público do Áfricas${d.evento ? ` para <b>${esc(d.evento)}</b>` : ""}. De 20 a 60 segundos, sem editar. Ele vai para o nosso Instagram e o nosso TikTok.</p>
${d.fala ? `<div class="conta"><b>Sugestão de fala</b> (pode usar as suas palavras):<br>"${esc(d.fala)}"</div>` : ""}
<p>Mande o arquivo original no campo de vídeos, mais abaixo. Por e-mail não precisa.</p></div>`;
  }
  if (d.pedido === "entrevista") {
    const lista = (d.perguntas || []).map((p) => `<li>${esc(p)}</li>`).join("");
    return `<div class="secao pedido"><h2><span class="n">★</span>O pedido para vocês: entrevista para o YouTube</h2>${ouvir(6)}
<p>Uma entrevista em vídeo sobre ${quem} para o nosso canal no YouTube, que vira também Reels e Shorts.</p>
${lista ? `<div class="conta"><b>As perguntas que preparamos</b><ol style="margin:8px 0 8px 18px;padding:0;line-height:1.6">${lista}</ol>✏️ <b>São sugestões: vocês podem mudar, acrescentar outras e não precisam responder todas.</b></div>` : ""}
<p><b>Como gravar:</b> celular <b>deitado</b>, quem fala no centro da imagem, lugar silencioso, <b>de 3 a 4 minutos</b> (pode ser mais). Mande o arquivo original no campo de vídeos, mais abaixo. Por e-mail não precisa.</p></div>`;
  }
  return "";
}

function formulario(t, d, erro = "") {
  const liberadas = (d.redes && d.redes.length ? d.redes : Object.keys(REDES)).filter((r) => REDES[r]);
  const caixas = liberadas.map((r) => `<label class="rede"><input type="checkbox" name="redes" value="${r}" checked>
<span>${REDES[r][0]}<small>${REDES[r][1]}</small></span></label>`).join("");
  const artista = esc(d.artista || "o artista");
  const soFotos = d.pedido === "fotos" && !d.link;
  const esq = soFotos
    ? `<div class="esq"><h1>Olá, ${esc(d.nome)}! Falta pouco para a sua pauta entrar no Áfricas.</h1>
<p>Recebemos a pauta da ${esc(d.assessoria || "sua assessoria")} e queremos publicar. Nesta página você manda as fotos, escolhe as redes e o collab. Tudo gratuito.</p>`
    : `<div class="esq"><h1>Olá, ${esc(d.nome)}! Vamos levar a sua matéria para as redes?</h1>
<p>A matéria da ${esc(d.assessoria || "sua assessoria")} já está no site. Nesta página você escolhe as redes, o collab e manda fotos e vídeos. Tudo gratuito.</p>
${ouvir(1)}${ilustracao()}${CAMINHO}</div>`;
  const dir = `<div class="dir">${erro ? `<div class="erro">${esc(erro)}</div>` : ""}${statusMateria(d)}${pedidoBloco(d)}
<form method="post" action="/enviar" id="form">
<input type="hidden" name="t" value="${esc(t)}"><input type="hidden" name="fotos" value="0"><input type="hidden" name="videos" value="0">

<div class="secao"><h2><span class="n">1</span>Redes</h2>
<label class="t" style="margin-top:4px">Em quais redes a matéria deve sair?<span class="dica">Marque pelo menos uma.</span></label>
<div class="redes">${caixas}</div>
<div class="conta">O envio segue a programação da nossa redação: pode sair logo ou entrar na fila, conforme o assunto e a rede.</div></div>

<div class="secao"><h2><span class="n">2</span>Instagram e collab</h2>${ouvir(2)}
<label class="t" style="margin-top:4px">Instagram da assessoria<span class="dica">${d.instagram ? "Já preenchido com o que vocês mandaram da última vez. Confira." : "Obrigatório."}</span></label>
<div class="campo"><b>@</b><input name="ig" required placeholder="instagram.da.assessoria" value="${esc(d.instagram || "")}" autocapitalize="none" autocomplete="off"></div>
<label class="t">Quer que o post saia em collab no Instagram?<span class="dica">Com collab, o post aparece também no perfil de quem você indicar. No máximo 3 perfis: é limite do Instagram.</span></label>
<div class="simnao"><label><input type="radio" name="collab" value="sim"${d.collab === "sim" ? " checked" : ""}> Sim</label><label><input type="radio" name="collab" value="nao"${d.collab === "nao" ? " checked" : ""}> Não</label></div>
<div id="collab-campos">
<label class="autoriza" style="margin-top:12px"><input type="checkbox" name="assessoria_collab" value="sim" id="acollab"${d.assessoria_collab ? " checked" : ""}><span><b style="color:#fff">Quero a assessoria no collab.</b> Assim sobram 2 espaços para os outros perfis.</span></label>
<label class="t" id="tit-perfis">Outros perfis no collab<span class="dica">O artista, o local ou o evento.</span></label>
<div class="campo"><b>@</b><input name="c1" placeholder="perfil" autocapitalize="none" autocomplete="off"></div>
<div class="campo"><b>@</b><input name="c2" placeholder="perfil (opcional)" autocapitalize="none" autocomplete="off"></div>
<div class="campo" id="c3"><b>@</b><input name="c3" placeholder="perfil (opcional)" autocapitalize="none" autocomplete="off"></div>
<label class="autoriza"><input type="checkbox" name="autoriza" value="sim" checked><span>Autorizo o Áfricas Play a marcar esses perfis e a convidá-los para collab nas publicações das nossas matérias.</span></label>
</div></div>

<div class="secao"><h2><span class="n">3</span>Fotos de ${artista}</h2>${ouvir(3)}
<div class="regra"><div><b>${MIN_FOTOS} a ${FOTOS_VIDEO - 1}</b><strong>Carrossel</strong> no Instagram e no Facebook. Algumas entram na matéria.</div>
<div><b>${FOTOS_VIDEO} ou mais</b><strong>Carrossel + vídeo</strong> com as fotos no nosso canal do YouTube.</div></div>
<p>${soFotos ? `As fotos são <b style="color:#fff">obrigatórias</b> para a matéria ir ao ar: <b style="color:#fff">no mínimo ${MIN_FOTOS}</b>.` : `As fotos são opcionais, mas quem mandar precisa mandar <b style="color:#fff">no mínimo ${MIN_FOTOS}</b>.`} JPG ou PNG, até ${MAX_MB_FOTO} MB cada, no mínimo 1080 pixels no lado menor, até ${MAX_FOTOS} fotos. Em cada uma, diga quem aparece. Todas ficam no banco de imagens do Áfricas, sempre com o crédito.</p>
<label class="t">Crédito das fotos<span class="dica">Nome do fotógrafo ou de quem cedeu. Preencha uma vez aqui e vale para todas. Só use o crédito de cada foto se for diferente.</span></label>
<input class="texto" id="credito" placeholder="Ex.: Foto: Maria Silva">
<label class="escolher"><b>Escolher fotos</b>toque aqui<input type="file" id="arquivos" accept="image/jpeg,image/png" multiple></label>
<div class="contador" id="cont-fotos"></div>
<div class="galeria" id="galeria"></div></div>

<div class="secao"><h2><span class="n">4</span>Vídeos prontos de ${artista}</h2>${ouvir(4)}
<p>Tem vídeo do lançamento, do show, do clipe ou de bastidores? Mande o <b style="color:#fff">arquivo original, sem editar</b>. A nossa equipe corta, edita e publica, sempre com o crédito de quem cedeu. Veja o nosso canal: <a href="${CANAL}" target="_blank" rel="noopener" style="color:var(--amarelo)">youtube.com/@Africasplay</a></p>
<div class="vids"><label class="vid"><div class="cel pe"></div><b>Celular em pé</b>para Instagram, Reels e Shorts<input type="file" accept="video/*" multiple data-formato="em_pe"></label>
<label class="vid"><div class="cel deit"></div><b>Celular deitado</b>para o nosso canal do YouTube<input type="file" accept="video/*" multiple data-formato="deitado"></label></div>
<div class="vlista" id="vlista"></div>
<div class="conta">Até ${MAX_VIDEOS} vídeos, com até ${MAX_GB_VIDEO} GB cada. Vídeo grande demora: deixe a página aberta até terminar.</div></div>

<div class="secao"><h2><span class="n">5</span>Sua ideia para o Áfricas</h2>
<p>Tem uma sugestão para melhorar o Áfricas, esta página ou o jeito de trabalhar com as assessorias? Toda semana a nossa equipe lê e avalia as ideias.</p>
<textarea class="texto" name="ideia" rows="3" maxlength="1500" placeholder="Opcional: escreva aqui a sua ideia"></textarea></div>

<div class="secao"><label class="autoriza" style="margin-top:6px"><input type="checkbox" id="autoriza-midia"><span>Declaro que temos o direito de ceder as fotos e os vídeos enviados e autorizo o Áfricas Play a publicá-los na matéria, nas redes, no canal do YouTube e no banco de imagens, sempre com o crédito.</span></label>
<input type="hidden" name="autoriza_midia" value="">
<button class="botao" type="submit" id="enviar">Enviar tudo</button>
<div class="barra" id="barra"><i></i></div><div class="conta" id="msg"></div></div>
</form>
<div class="links"><a href="/recusar?t=${encodeURIComponent(t)}&tipo=sem_interesse">Não temos interesse</a>
<a href="/recusar?t=${encodeURIComponent(t)}&tipo=descadastrar">Não quero mais receber e-mails</a></div>
${LOJAS}</div>
<script>${scriptFormulario(t, d)}</script>`;
  return pagina(esq + dir);
}

function scriptFormulario(t, d = {}) {
  return `(function(){
var T=${JSON.stringify(t)},OBRIG=${d.pedido === "fotos" && !d.link ? "true" : "false"},MINF=${MIN_FOTOS},MAXF=${MAX_FOTOS},MBF=${MAX_MB_FOTO}*1048576,MAXV=${MAX_VIDEOS},GBV=${MAX_GB_VIDEO}*1073741824,PARTE=${PARTE_MB}*1048576;
var $=function(s){return document.querySelector(s)},fotos=[],videos=[],tocando=null;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
/* áudios */
document.querySelectorAll(".ouvir").forEach(function(b){b.style.display="none";fetch(b.dataset.audio,{method:"HEAD"}).then(function(r){if(r.ok)b.style.display="inline-flex"}).catch(function(){});var a=new Audio();a.preload="none";a.src=b.dataset.audio;
 a.onerror=function(){b.style.display="none"};a.onended=function(){b.textContent="▶ Ouça a explicação"};
 b.addEventListener("click",function(){if(tocando&&tocando!==a){tocando.pause();tocando.currentTime=0;document.querySelectorAll(".ouvir").forEach(function(x){x.textContent="▶ Ouça a explicação"})}
  if(a.paused){a.play();tocando=a;b.textContent="❚❚ Pausar"}else{a.pause();b.textContent="▶ Ouça a explicação"}})});
/* collab */
function collab(){var s=document.querySelector("input[name=collab]:checked");$("#collab-campos").style.display=s&&s.value==="sim"?"block":"none";
 var ac=$("#acollab").checked;$("#c3").style.display=ac?"none":"flex";if(ac)$("#c3 input").value="";
 $("#tit-perfis").firstChild.textContent=ac?"Mais 2 perfis no collab":"Até 3 perfis no collab"}
document.querySelectorAll("input[name=collab]").forEach(function(r){r.addEventListener("change",collab)});$("#acollab").addEventListener("change",collab);collab();
/* fotos */
function contar(){var n=fotos.filter(function(f){return f.ok}).length,c=$("#cont-fotos");
 if(!n){c.textContent="";c.className="contador";return}
 if(n<MINF){c.textContent=n+" foto(s). Faltam "+(MINF-n)+" para o mínimo de "+MINF+".";c.className="contador falta"}
 else{c.textContent=n+" fotos: "+(n>=${FOTOS_VIDEO}?"carrossel + vídeo no YouTube ✓":"carrossel ✓ (com ${FOTOS_VIDEO} ou mais, também vira vídeo)");c.className="contador ok"}}
$("#arquivos").addEventListener("change",function(){var inp=this;Array.prototype.forEach.call(inp.files,function(f){
 if(fotos.length>=MAXF)return;var it={f:f,ok:true};fotos.push(it);var el=document.createElement("div");el.className="fotoitem";it.el=el;var url=URL.createObjectURL(f);
 el.innerHTML='<img src="'+url+'"><div class="cs"><div class="st">'+esc(f.name)+' · <a href="#" style="color:var(--cinza)">tirar</a></div><input class="texto pessoa" placeholder="Quem aparece na foto? (obrigatório)"><input class="texto cred" placeholder="Crédito (se for diferente)"><div class="aviso"></div></div>';
 $("#galeria").appendChild(el);el.querySelector("a").onclick=function(e){e.preventDefault();fotos.splice(fotos.indexOf(it),1);el.remove();contar()};
 function erro(t){it.ok=false;el.classList.add("ruim");el.querySelector(".aviso").textContent=t;contar()}
 if(!/^image\\/(jpeg|png)$/.test(f.type))erro("Só JPG ou PNG.");else if(f.size>MBF)erro("Maior que ${MAX_MB_FOTO} MB.");
 var im=new Image();im.onload=function(){if(Math.min(im.naturalWidth,im.naturalHeight)<1080)erro("Pequena demais: precisa de 1080 pixels no lado menor.")};im.src=url;});inp.value="";contar()});
/* vídeos */
function listarV(){$("#vlista").innerHTML="";videos.forEach(function(v,i){var d=document.createElement("div");
 d.innerHTML="<span>"+(v.formato==="em_pe"?"📱 Em pé":"🖥️ Deitado")+" · "+esc(v.f.name)+" ("+Math.round(v.f.size/1048576)+" MB)</span><a href='#' style='color:var(--cinza)'>tirar</a>";
 d.querySelector("a").onclick=function(e){e.preventDefault();videos.splice(i,1);listarV()};v.el=d;$("#vlista").appendChild(d)})}
document.querySelectorAll(".vid input").forEach(function(inp){inp.addEventListener("change",function(){Array.prototype.forEach.call(inp.files,function(f){
 if(videos.length>=MAXV){$("#msg").textContent="Limite de "+MAXV+" vídeos.";return}
 if(f.size>GBV){$("#msg").textContent=f.name+": maior que ${MAX_GB_VIDEO} GB.";return}
 if(!/^video\\//.test(f.type)){$("#msg").textContent=f.name+": não é vídeo.";return}
 videos.push({f:f,formato:inp.dataset.formato})});inp.value="";listarV()})});
/* envio */
async function post(url,corpo){var r=await fetch(url,{method:"POST",body:corpo});var d=await r.json();if(!d.ok)throw new Error(d.erro||"falhou");return d}
function barra(p){$("#barra").style.display="block";$("#barra i").style.width=Math.round(p*100)+"%"}
$("#form").addEventListener("submit",async function(e){e.preventDefault();var m=$("#msg"),fm=this;
 if(!fm.querySelectorAll("input[name=redes]:checked").length){m.textContent="Marque pelo menos uma rede.";return}
 if(!fm.ig.value.trim()){m.textContent="Preencha o Instagram da assessoria.";fm.ig.focus();return}
 var cs=document.querySelector("input[name=collab]:checked");if(!cs){m.textContent="Diga se quer collab (Sim ou Não).";return}
 if(cs.value==="sim"&&!$("#acollab").checked&&!fm.c1.value.trim()){m.textContent="Escreva pelo menos um perfil para o collab, marque a assessoria no collab ou escolha Não.";return}
 var boas=fotos.filter(function(f){return f.ok});
 if(OBRIG&&boas.length<MINF){m.textContent="Para a matéria ir ao ar, mande no mínimo "+MINF+" fotos.";$("#arquivos").focus();return}
 if(boas.length&&boas.length<MINF){m.textContent="Mande no mínimo "+MINF+" fotos (ou nenhuma).";return}
 var cred=$("#credito").value.trim();if(!cred&&boas.some(function(f){return !f.el.querySelector(".cred").value.trim()})){m.textContent="Falta o crédito: preencha o crédito geral lá em cima ou o crédito em cada foto.";$("#credito").focus();return}
 for(var i=0;i<boas.length;i++){if(!boas[i].el.querySelector(".pessoa").value.trim()){m.textContent="Diga quem aparece em cada foto.";boas[i].el.querySelector(".pessoa").focus();return}}
 if((boas.length||videos.length)&&!$("#autoriza-midia").checked){m.textContent="Marque a autorização de uso das fotos e dos vídeos.";return}
 var bt=$("#enviar");bt.disabled=true;
 var total=boas.reduce(function(s,f){return s+f.f.size},0)+videos.reduce(function(s,v){return s+v.f.size},0),feito=0,nf=0,nv=0;
 try{
  for(var j=0;j<boas.length;j++){var it=boas[j];if(it.feito){nf++;continue}m.textContent="Enviando foto "+(j+1)+" de "+boas.length+"...";
   var fd=new FormData();fd.append("t",T);fd.append("foto",it.f);fd.append("pessoa",it.el.querySelector(".pessoa").value.trim());fd.append("credito",it.el.querySelector(".cred").value.trim()||cred);
   await post("/foto",fd);it.feito=true;nf++;feito+=it.f.size;barra(total?feito/total:1);it.el.querySelector(".aviso").style.color="#2fbf71";it.el.querySelector(".aviso").textContent="Enviada ✓"}
  for(var k=0;k<videos.length;k++){var v=videos[k];if(v.feito){nv++;continue}
   var ini=new FormData();ini.append("t",T);ini.append("nome",v.f.name);ini.append("tipo",v.f.type);ini.append("formato",v.formato);ini.append("tamanho",v.f.size);
   var up=await post("/video/iniciar",ini),partes=[],n=Math.ceil(v.f.size/PARTE)||1;
   for(var p=0;p<n;p++){m.textContent="Enviando vídeo "+(k+1)+" de "+videos.length+" (parte "+(p+1)+" de "+n+")... deixe a página aberta.";
    var pedaco=v.f.slice(p*PARTE,Math.min(v.f.size,(p+1)*PARTE));
    var r=await fetch("/video/parte?t="+encodeURIComponent(T)+"&key="+encodeURIComponent(up.key)+"&id="+encodeURIComponent(up.id)+"&n="+(p+1),{method:"PUT",body:pedaco});
    var dp=await r.json();if(!dp.ok)throw new Error(dp.erro||"falha no vídeo");partes.push({partNumber:p+1,etag:dp.etag});feito+=pedaco.size;barra(total?feito/total:1)}
   var fim=new FormData();fim.append("t",T);fim.append("key",up.key);fim.append("id",up.id);fim.append("partes",JSON.stringify(partes));
   await post("/video/concluir",fim);v.feito=true;nv++;v.el.style.borderLeft="3px solid #2fbf71"}
 }catch(err){bt.disabled=false;m.textContent="Parou no meio: "+err.message+". Aperte Enviar tudo de novo para continuar (o que já foi não é enviado outra vez).";return}
 fm.fotos.value=nf;fm.videos.value=nv;fm.autoriza_midia.value=$("#autoriza-midia").checked?"sim":"";m.textContent="Finalizando...";fm.submit()});
})();`;
}

async function guardar(env, t, d, resposta) {
  const quando = new Date().toISOString();
  await env.KV.put(`r:${quando}:${t}`, JSON.stringify({ token: t, email: d.email, quando, ...resposta }));
}

async function contar(env, prefixo) {
  let n = 0, cursor;
  do {
    const l = await env.R2.list({ prefix: prefixo, cursor, limit: 1000 });
    n += l.objects.length;
    cursor = l.truncated ? l.cursor : undefined;
  } while (cursor);
  return n;
}

function carimbo() {
  return new Date().toISOString().replace(/[:.]/g, "-") + "-" + Math.random().toString(36).slice(2, 7);
}

function extensao(nome, padrao) {
  const m = String(nome || "").toLowerCase().match(/\.([a-z0-9]{2,5})$/);
  return m ? m[1] : padrao;
}

async function pagDados(env, t) {
  return t ? await env.KV.get(`p:${t}`, "json") : null;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const t = (url.searchParams.get("t") || "").trim();

    // Áudios explicativos (voz do Radar), servidos do R2
    const ma = url.pathname.match(/^\/audio\/(\d{1,2})\.mp3$/);
    if (ma) {
      const o = await env.R2.get(`audios/${ma[1]}.mp3`);
      if (!o) return new Response("", { status: 404 });
      return new Response(o.body, { headers: { "content-type": "audio/mpeg", "cache-control": "public, max-age=3600" } });
    }

    if (request.method === "POST" && url.pathname === "/foto") {
      const f = await request.formData();
      const tk = String(f.get("t") || "");
      const d = await pagDados(env, tk);
      if (!d) return json({ ok: false, erro: "Link expirado ou inválido." }, 400);
      const arq = f.get("foto");
      const pessoa = String(f.get("pessoa") || "").trim().slice(0, 200);
      const credito = String(f.get("credito") || "").trim().slice(0, 200);
      if (!arq || typeof arq === "string") return json({ ok: false, erro: "Arquivo não recebido." }, 400);
      if (!/^image\/(jpeg|png)$/.test(arq.type)) return json({ ok: false, erro: "Só JPG ou PNG." }, 400);
      if (arq.size > MAX_MB_FOTO * 1048576) return json({ ok: false, erro: `Maior que ${MAX_MB_FOTO} MB.` }, 400);
      if (!pessoa || !credito) return json({ ok: false, erro: "Falta dizer quem aparece ou o crédito." }, 400);
      if ((await contar(env, `fotos/${tk}/`)) >= MAX_FOTOS) return json({ ok: false, erro: `Limite de ${MAX_FOTOS} fotos.` }, 400);
      const chave = `fotos/${tk}/${carimbo()}.${arq.type === "image/png" ? "png" : "jpg"}`;
      await env.R2.put(chave, arq.stream(), {
        httpMetadata: { contentType: arq.type },
        customMetadata: { email: d.email || "", pessoa, credito, nome: String(arq.name || "").slice(0, 120), materia: (d.materia || "").slice(0, 200) },
      });
      // 09/12/2026: o robô da triagem lê quem aparece em cada foto por aqui (conferência foto × nome)
      await env.KV.put(`f:${tk}:${chave}`, JSON.stringify({ key: chave, pessoa, credito, nome: String(arq.name || "").slice(0, 120) }));
      return json({ ok: true });
    }

    if (request.method === "POST" && url.pathname === "/video/iniciar") {
      const f = await request.formData();
      const tk = String(f.get("t") || "");
      const d = await pagDados(env, tk);
      if (!d) return json({ ok: false, erro: "Link expirado ou inválido." }, 400);
      const tipo = String(f.get("tipo") || "");
      const tamanho = Number(f.get("tamanho") || 0);
      const formato = f.get("formato") === "deitado" ? "deitado" : "em_pe";
      if (!/^video\//.test(tipo)) return json({ ok: false, erro: "Não é vídeo." }, 400);
      if (tamanho > MAX_GB_VIDEO * 1073741824) return json({ ok: false, erro: `Maior que ${MAX_GB_VIDEO} GB.` }, 400);
      if ((await contar(env, `videos/${tk}/`)) >= MAX_VIDEOS) return json({ ok: false, erro: `Limite de ${MAX_VIDEOS} vídeos.` }, 400);
      const key = `videos/${tk}/${formato}-${carimbo()}.${extensao(f.get("nome"), "mp4")}`;
      const up = await env.R2.createMultipartUpload(key, {
        httpMetadata: { contentType: tipo },
        customMetadata: { email: d.email || "", formato, nome: String(f.get("nome") || "").slice(0, 120), materia: (d.materia || "").slice(0, 200) },
      });
      return json({ ok: true, key, id: up.uploadId });
    }

    if (request.method === "PUT" && url.pathname === "/video/parte") {
      const key = url.searchParams.get("key") || "";
      const id = url.searchParams.get("id") || "";
      const n = Number(url.searchParams.get("n") || 0);
      if (!t || !key.startsWith(`videos/${t}/`) || !(await pagDados(env, t))) return json({ ok: false, erro: "Link inválido." }, 400);
      if (!(n >= 1 && n <= 10000)) return json({ ok: false, erro: "Parte inválida." }, 400);
      try {
        const up = env.R2.resumeMultipartUpload(key, id);
        const parte = await up.uploadPart(n, request.body);
        return json({ ok: true, etag: parte.etag });
      } catch (e) {
        return json({ ok: false, erro: "Falha ao guardar esta parte. Tente de novo." }, 500);
      }
    }

    if (request.method === "POST" && url.pathname === "/video/concluir") {
      const f = await request.formData();
      const tk = String(f.get("t") || "");
      const key = String(f.get("key") || "");
      if (!key.startsWith(`videos/${tk}/`) || !(await pagDados(env, tk))) return json({ ok: false, erro: "Link inválido." }, 400);
      try {
        const up = env.R2.resumeMultipartUpload(key, String(f.get("id") || ""));
        await up.complete(JSON.parse(String(f.get("partes") || "[]")));
        return json({ ok: true });
      } catch (e) {
        return json({ ok: false, erro: "Não foi possível juntar o vídeo. Tente de novo." }, 500);
      }
    }

    if (request.method === "POST" && url.pathname === "/enviar") {
      const f = await request.formData();
      const tk = String(f.get("t") || "");
      const d = await pagDados(env, tk);
      if (!d) return pagina(`<h1>Link expirado ou inválido.</h1><p>Responda o nosso e-mail que a gente resolve.</p>`, RODAPE, true);
      const liberadas = (d.redes && d.redes.length ? d.redes : Object.keys(REDES)).filter((r) => REDES[r]);
      const redes = f.getAll("redes").map(String).filter((r) => liberadas.includes(r));
      const ig = limpar(f.get("ig"));
      const collab = f.get("collab") === "sim" ? "sim" : f.get("collab") === "nao" ? "nao" : "";
      const comAssessoria = collab === "sim" && f.get("assessoria_collab") === "sim";
      const outros = [];
      for (const s of [f.get("c1"), f.get("c2"), comAssessoria ? "" : f.get("c3")]) {
        const h = limpar(s);
        if (h && h !== ig && !outros.includes(h)) outros.push(h);
      }
      if (!redes.length) return formulario(tk, d, "Marque pelo menos uma rede.");
      if (!ARROBA.test(ig)) return formulario(tk, d, "Confira o Instagram da assessoria: use só o @, sem espaços.");
      if (!collab) return formulario(tk, d, "Diga se quer collab (Sim ou Não).");
      const ruim = outros.find((h) => !ARROBA.test(h));
      if (ruim) return formulario(tk, d, `Confira o perfil @${ruim}: use só o @, sem espaços.`);
      const collabs = collab === "sim" ? (comAssessoria ? [ig, ...outros] : outros).slice(0, 3) : [];
      if (collab === "sim" && !collabs.length) return formulario(tk, d, "Escreva pelo menos um perfil para o collab, ou marque Não.");
      const nf = await contar(env, `fotos/${tk}/`);
      const nv = await contar(env, `videos/${tk}/`);
      if (d.pedido === "fotos" && !d.link && nf < MIN_FOTOS) return formulario(tk, d, `Para a matéria ir ao ar, mande no mínimo ${MIN_FOTOS} fotos.`);
      await guardar(env, tk, d, {
        tipo: "redes", redes, instagram: ig, collab, assessoria_no_collab: comAssessoria, collabs,
        autoriza_collab: collab === "sim" && f.get("autoriza") === "sim",
        fotos: nf, videos: nv, autoriza_midia: f.get("autoriza_midia") === "sim",
        ideia: String(f.get("ideia") || "").trim().slice(0, 1500),
      });
      const nomes = redes.map((r) => REDES[r][0]).join(", ");
      const usoFotos = nf >= FOTOS_VIDEO ? "carrossel e vídeo no YouTube" : nf >= MIN_FOTOS ? "carrossel" : "";
      const esq = `<div class="esq"><div class="ok">✓</div><h1>Pronto, ${esc(d.nome)}! Recebemos tudo.</h1>
<div class="lista"><div>Redes: <b>${esc(nomes)}</b></div><div>Instagram da assessoria: <b>@${esc(ig)}</b></div>
<div>Collab: <b>${collab === "sim" ? collabs.map((h) => "@" + esc(h)).join(" ") : "não"}</b></div>
<div>Fotos: <b>${nf}${usoFotos ? " (" + usoFotos + ")" : ""}</b></div><div>Vídeos: <b>${nv}</b></div></div>
<p>${d.pedido === "fotos" && !d.link ? "Com as fotos, a matéria vai ao ar no site e no app em breve. Avisamos por e-mail com o link." : "A matéria entra na programação da nossa redação."}${collab === "sim" ? " Quando o post sair, é só aceitar o convite de collab que chega no Instagram." : ""}</p></div>`;
      const dir = `<div class="dir">${statusMateria(d, "pedido recebido: " + esc(nomes))}${CAMINHO}${LOJAS}</div>`;
      return pagina(esq + dir, `<div class="rodape">Errou algum @? É só responder o nosso e-mail com o certo. Dúvidas: redacao@africas.com.br ou WhatsApp (11) 95606-0503.</div>`);
    }

    if (url.pathname === "/recusar") {
      const d = await pagDados(env, t);
      if (!d) return pagina(`<h1>Link expirado ou inválido.</h1><p>Responda o nosso e-mail que a gente resolve.</p>`, RODAPE, true);
      const tipo = url.searchParams.get("tipo") === "descadastrar" ? "descadastrar" : "sem_interesse";
      await guardar(env, t, d, { tipo });
      return pagina(tipo === "descadastrar"
        ? `<h1>Tudo certo, ${esc(d.nome)}.</h1><p>Vocês não vão mais receber os nossos e-mails. Se mudarem de ideia, é só escrever para redacao@africas.com.br.</p>`
        : `<h1>Obrigado pelo retorno, ${esc(d.nome)}.</h1><p>Não vamos mais insistir neste convite. As portas continuam abertas para as pautas de vocês.</p>`, RODAPE, true);
    }

    if (url.pathname === "/" && t) {
      const d = await pagDados(env, t);
      if (d) return formulario(t, d);
    }
    return pagina(`<h1>Parceria Multimídia Preta</h1><p>Este endereço é aberto pelo link que enviamos por e-mail. Dúvidas? Escreva para redacao@africas.com.br.</p>`, RODAPE, true);
  },
};
