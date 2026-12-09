// Formulário das assessorias do Áfricas Play.
// Versão 2 (09/12/2026, pedido do Washington): matéria primeiro, escolha das redes, collab opcional com 3 espaços livres,
// Instagram da assessoria obrigatório (só para o cadastro), página de fotos e tela larga no computador.
// Roda no Cloudflare Workers (grátis). Os dados ficam no KV "assessorias":
//   p:<token>               -> dados da página (nome, assessoria, e-mail, matéria, link, redes liberadas), gravados pelo robô
//   r:<data>:<token>        -> respostas (redes, collab, Instagram), lidas e apagadas pelo robô
//   f:<token>:<data>:<n>    -> fotos enviadas (arquivo + metadados: quem aparece, crédito), lidas e apagadas pelo robô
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
const ARROBA = /^[a-z0-9_](?:[a-z0-9_.]{0,28}[a-z0-9_])?$/;
const MAX_FOTOS = 20;
const MAX_MB = 10;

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

function statusMateria(d, redesOk = "", falta = "falta você escolher abaixo") {
  const ver = d.link ? `<br><a class="ver" href="${esc(d.link)}" target="_blank" rel="noopener">Ver a matéria</a>` : "";
  return `<div class="status">
<div class="lin"><i>✅</i><div><span class="tit">Sua matéria já está no site</span>${d.materia ? `<br>"${esc(d.materia)}"` : ""}${ver}</div></div>
<div class="lin"><i>${redesOk ? "✅" : "⏳"}</i><div><span class="tit">Nas redes:</span> ${redesOk || falta}</div></div></div>`;
}

function formulario(t, d, erro = "", v = {}) {
  const liberadas = (d.redes && d.redes.length ? d.redes : Object.keys(REDES)).filter((r) => REDES[r]);
  const marcadas = v.redes || liberadas;
  const caixas = liberadas.map((r) => `<label class="rede"><input type="checkbox" name="redes" value="${r}" ${marcadas.includes(r) ? "checked" : ""}>
<span>${REDES[r][0]}<small>${REDES[r][1]}</small></span></label>`).join("");
  const collabSim = v.collab === "sim";
  const c = v.collabs || [];
  const esq = `<div class="esq"><h1>Olá, ${esc(d.nome)}! Vamos levar a sua matéria para as redes?</h1>
<p>A matéria da ${esc(d.assessoria || "sua assessoria")} já está no site. Agora você escolhe em quais redes ela sai e se quer collab no Instagram. Continua gratuito.</p>
${ilustracao()}${CAMINHO}</div>`;
  const dir = `<div class="dir">${erro ? `<div class="erro">${esc(erro)}</div>` : ""}${statusMateria(d)}
<form method="post" action="/enviar">
<input type="hidden" name="t" value="${esc(t)}">
<label class="t">Em quais redes a matéria deve sair?<span class="dica">Marque pelo menos uma.</span></label>
<div class="redes">${caixas}</div>
<div class="conta">O envio segue a programação da nossa redação: pode sair logo ou entrar na fila, conforme o assunto e a rede.</div>

<label class="t">Instagram da assessoria<span class="dica">Obrigatório. É para o nosso cadastro e não ocupa vaga no collab.</span></label>
<div class="campo"><b>@</b><input name="ig" required placeholder="instagram.da.assessoria" value="${esc(v.ig ?? d.instagram ?? "")}" autocapitalize="none" autocomplete="off"></div>

<label class="t">Quer que o post saia em collab no Instagram?<span class="dica">Com collab, o post aparece também no perfil de quem você indicar.</span></label>
<div class="simnao"><label><input type="radio" name="collab" value="sim" ${collabSim ? "checked" : ""}> Sim</label>
<label><input type="radio" name="collab" value="nao" ${v.collab === "nao" ? "checked" : ""}> Não</label></div>
<div id="collab-campos">
<label class="t">Até 3 perfis no collab<span class="dica">Você escolhe: a assessoria, o artista, o local ou o evento. É limite do Instagram.</span></label>
<div class="campo"><b>@</b><input name="c1" placeholder="perfil 1" value="${esc(c[0] || "")}" autocapitalize="none" autocomplete="off"></div>
<div class="campo"><b>@</b><input name="c2" placeholder="perfil 2 (opcional)" value="${esc(c[1] || "")}" autocapitalize="none" autocomplete="off"></div>
<div class="campo"><b>@</b><input name="c3" placeholder="perfil 3 (opcional)" value="${esc(c[2] || "")}" autocapitalize="none" autocomplete="off"></div>
<label class="autoriza"><input type="checkbox" name="autoriza" value="sim" checked><span>Autorizo o Áfricas Play a marcar esses perfis e a convidá-los para collab nas publicações das nossas matérias.</span></label>
</div>
<button class="botao" type="submit">Enviar para as redes</button>
</form>
<a class="botao sec" href="/fotos?t=${encodeURIComponent(t)}">Mandar mais fotos de ${esc(d.artista || "seu artista")}</a>
<div class="links"><a href="/recusar?t=${encodeURIComponent(t)}&tipo=sem_interesse">Não temos interesse</a>
<a href="/recusar?t=${encodeURIComponent(t)}&tipo=descadastrar">Não quero mais receber e-mails</a></div>
${LOJAS}</div>
<script>(function(){var b=document.getElementById("collab-campos");function a(){var s=document.querySelector('input[name=collab]:checked');b.style.display=s&&s.value==="sim"?"block":"none"}
document.querySelectorAll('input[name=collab]').forEach(function(r){r.addEventListener("change",a)});a()})();</script>`;
  return pagina(esq + dir);
}

function paginaFotos(t, d, ja) {
  const resta = Math.max(0, MAX_FOTOS - ja);
  const esq = `<div class="esq"><h1>Mande mais fotos de ${esc(d.artista || "seu artista")}</h1>
<p>Com boas fotos, a matéria fica mais bonita e o artista ganha mais espaço no Áfricas.</p>
<div class="usos"><div class="uso"><b>Na matéria</b>um conjunto pequeno e bem montado</div>
<div class="uso"><b>No carrossel</b>Instagram e Facebook</div><div class="uso"><b>No YouTube</b>vídeo com as melhores fotos</div></div>
<p style="margin-top:12px">Regras: JPG ou PNG, até ${MAX_MB} MB cada, no mínimo 1080 pixels no lado menor, até ${MAX_FOTOS} fotos por matéria. Em cada foto, diga quem aparece. Isso evita foto com o nome errado.</p>
${statusMateria(d, "", "a escolha das redes fica no link “Voltar para a escolha das redes”")}</div>`;
  const dir = `<div class="dir">${resta === 0 ? `<div class="erro">Já recebemos ${MAX_FOTOS} fotos desta matéria. Obrigado!</div>` : `
<label class="t">Crédito das fotos<span class="dica">Obrigatório. Nome do fotógrafo ou de quem cedeu. Vale para todas; dá para mudar em cada foto.</span></label>
<input class="texto" id="credito" placeholder="Ex.: Foto: Maria Silva">
<label class="escolher"><b>Escolher fotos</b>toque aqui (ainda dá para mandar ${resta})<input type="file" id="arquivos" accept="image/jpeg,image/png" multiple></label>
<div class="galeria" id="galeria"></div>
<label class="autoriza"><input type="checkbox" id="autoriza"><span>Declaro que temos o direito de ceder estas fotos e autorizo o Áfricas Play a usá-las na matéria, nas redes, no YouTube e no banco de imagens do Áfricas, sempre com o crédito.</span></label>
<button class="botao" id="enviar" type="button">Enviar fotos</button>
<div class="conta" id="msg"></div>`}
<div class="links"><a href="/?t=${encodeURIComponent(t)}">Voltar para a escolha das redes</a></div></div>
<script>(function(){
var T=${JSON.stringify(t)},RESTA=${resta},MAX=${MAX_MB}*1048576,itens=[];
var g=document.getElementById("galeria"),inp=document.getElementById("arquivos"),msg=document.getElementById("msg"),bt=document.getElementById("enviar");
if(!inp)return;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
inp.addEventListener("change",function(){Array.prototype.forEach.call(inp.files,function(f){
 if(itens.length>=RESTA){msg.textContent="Limite de fotos atingido.";return}
 var it={f:f,ok:true,av:""};itens.push(it);var el=document.createElement("div");el.className="fotoitem";it.el=el;
 var url=URL.createObjectURL(f);
 el.innerHTML='<img src="'+url+'"><div class="cs"><div class="st">'+esc(f.name)+'</div><input class="texto pessoa" placeholder="Quem aparece na foto? (obrigatório)"><input class="texto cred" placeholder="Crédito (se for diferente)"><div class="aviso"></div></div>';
 g.appendChild(el);
 function erro(t){it.ok=false;el.classList.add("ruim");el.querySelector(".aviso").textContent=t}
 if(!/^image\\/(jpeg|png)$/.test(f.type))erro("Só JPG ou PNG.");else if(f.size>MAX)erro("Maior que ${MAX_MB} MB.");
 var im=new Image();im.onload=function(){if(Math.min(im.naturalWidth,im.naturalHeight)<1080)erro("Pequena demais: precisa de 1080 pixels no lado menor.")};im.src=url;
});inp.value=""});
bt.addEventListener("click",async function(){
 var cred=document.getElementById("credito").value.trim(),boas=itens.filter(function(i){return i.ok&&!i.feito});
 if(!boas.length){msg.textContent="Escolha pelo menos uma foto válida.";return}
 if(!cred){msg.textContent="Preencha o crédito das fotos.";return}
 for(var i=0;i<boas.length;i++){if(!boas[i].el.querySelector(".pessoa").value.trim()){msg.textContent="Diga quem aparece em cada foto.";boas[i].el.querySelector(".pessoa").focus();return}}
 if(!document.getElementById("autoriza").checked){msg.textContent="Marque a autorização de uso.";return}
 bt.disabled=true;var enviadas=0;
 for(var j=0;j<boas.length;j++){var it=boas[j],fd=new FormData();
  fd.append("t",T);fd.append("foto",it.f);fd.append("pessoa",it.el.querySelector(".pessoa").value.trim());
  fd.append("credito",it.el.querySelector(".cred").value.trim()||cred);fd.append("autoriza","sim");
  msg.textContent="Enviando "+(j+1)+" de "+boas.length+"...";
  try{var r=await fetch("/foto",{method:"POST",body:fd}),d=await r.json();
   if(d.ok){it.feito=true;enviadas++;it.el.querySelector(".aviso").style.color="#2fbf71";it.el.querySelector(".aviso").textContent="Enviada ✓"}
   else{it.el.querySelector(".aviso").textContent=d.erro||"Não foi possível enviar."}}catch(e){it.el.querySelector(".aviso").textContent="Falha na conexão. Tente de novo."}}
 bt.disabled=false;msg.textContent=enviadas?("Pronto! "+enviadas+" foto(s) recebida(s). Obrigado!"):"Nenhuma foto foi enviada.";
});})();</script>`;
  return pagina(esq + dir);
}

async function guardar(env, t, d, resposta) {
  const quando = new Date().toISOString();
  await env.KV.put(`r:${quando}:${t}`, JSON.stringify({ token: t, email: d.email, quando, ...resposta }));
}

async function contarFotos(env, t) {
  const l = await env.KV.list({ prefix: `f:${t}:`, limit: 1000 });
  return l.keys.length;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const t = (url.searchParams.get("t") || "").trim();

    if (request.method === "POST" && url.pathname === "/enviar") {
      const f = await request.formData();
      const tk = String(f.get("t") || "");
      const d = tk && (await env.KV.get(`p:${tk}`, "json"));
      if (!d) return pagina(`<h1>Link expirado ou inválido.</h1><p>Responda o nosso e-mail que a gente resolve.</p>`, RODAPE, true);
      const liberadas = (d.redes && d.redes.length ? d.redes : Object.keys(REDES)).filter((r) => REDES[r]);
      const redes = f.getAll("redes").map(String).filter((r) => liberadas.includes(r));
      const ig = limpar(f.get("ig"));
      const collab = f.get("collab") === "sim" ? "sim" : f.get("collab") === "nao" ? "nao" : "";
      const collabs = [];
      for (const s of [f.get("c1"), f.get("c2"), f.get("c3")]) {
        const h = limpar(s);
        if (h && !collabs.includes(h)) collabs.push(h);
      }
      const v = { redes, ig, collab, collabs };
      if (!redes.length) return formulario(tk, d, "Marque pelo menos uma rede.", v);
      if (!ARROBA.test(ig)) return formulario(tk, d, "Confira o Instagram da assessoria: use só o @, sem espaços.", v);
      if (!collab) return formulario(tk, d, "Diga se quer collab (Sim ou Não).", v);
      if (collab === "sim") {
        if (!collabs.length) return formulario(tk, d, "Escreva pelo menos um perfil para o collab, ou marque Não.", v);
        const ruim = collabs.find((h) => !ARROBA.test(h));
        if (ruim) return formulario(tk, d, `Confira o perfil @${ruim}: use só o @, sem espaços.`, v);
      }
      const autoriza = collab === "sim" && f.get("autoriza") === "sim";
      await guardar(env, tk, d, { tipo: "redes", redes, instagram: ig, collab, collabs: collab === "sim" ? collabs : [], autoriza });
      const nomes = redes.map((r) => REDES[r][0]).join(", ");
      const esq = `<div class="esq"><div class="ok">✓</div><h1>Pronto, ${esc(d.nome)}! Recebemos a sua escolha.</h1>
<div class="lista"><div>Redes: <b>${esc(nomes)}</b></div><div>Instagram da assessoria: <b>@${esc(ig)}</b></div>
<div>Collab: <b>${collab === "sim" ? collabs.map((h) => "@" + esc(h)).join(" ") : "não"}</b></div></div>
<p>A matéria entra na programação da nossa redação.${collab === "sim" ? " Quando o post sair, é só aceitar o convite de collab que chega no Instagram." : ""}</p>${CAMINHO}</div>`;
      const dir = `<div class="dir">${statusMateria(d, "pedido recebido: " + esc(nomes))}
<h2>Que tal mandar mais fotos?</h2><p>Elas entram na matéria, no carrossel e no vídeo do YouTube, sempre com o crédito.</p>
<a class="botao" href="/fotos?t=${encodeURIComponent(tk)}">Mandar fotos</a>${LOJAS}</div>`;
      return pagina(esq + dir, `<div class="rodape">Errou algum @? É só responder o nosso e-mail com o certo. Dúvidas: redacao@africas.com.br ou WhatsApp (11) 95606-0503.</div>`);
    }

    if (request.method === "POST" && url.pathname === "/foto") {
      const f = await request.formData();
      const tk = String(f.get("t") || "");
      const d = tk && (await env.KV.get(`p:${tk}`, "json"));
      if (!d) return json({ ok: false, erro: "Link expirado ou inválido." }, 400);
      const arq = f.get("foto");
      const pessoa = String(f.get("pessoa") || "").trim().slice(0, 200);
      const credito = String(f.get("credito") || "").trim().slice(0, 200);
      if (!arq || typeof arq === "string") return json({ ok: false, erro: "Arquivo não recebido." }, 400);
      if (!/^image\/(jpeg|png)$/.test(arq.type)) return json({ ok: false, erro: "Só JPG ou PNG." }, 400);
      if (arq.size > MAX_MB * 1048576) return json({ ok: false, erro: `Maior que ${MAX_MB} MB.` }, 400);
      if (!pessoa || !credito) return json({ ok: false, erro: "Falta dizer quem aparece ou o crédito." }, 400);
      if (f.get("autoriza") !== "sim") return json({ ok: false, erro: "Falta a autorização de uso." }, 400);
      if ((await contarFotos(env, tk)) >= MAX_FOTOS) return json({ ok: false, erro: `Limite de ${MAX_FOTOS} fotos.` }, 400);
      const quando = new Date().toISOString();
      const n = Math.random().toString(36).slice(2, 8);
      await env.KV.put(`f:${tk}:${quando}:${n}`, await arq.arrayBuffer(), {
        metadata: { email: d.email, pessoa, credito, tipo: arq.type, nome: String(arq.name || "").slice(0, 120), quando, materia: d.materia || "" },
      });
      return json({ ok: true });
    }

    if (url.pathname === "/fotos" && t) {
      const d = await env.KV.get(`p:${t}`, "json");
      if (d) return paginaFotos(t, d, await contarFotos(env, t));
    }

    if (url.pathname === "/recusar") {
      const d = t && (await env.KV.get(`p:${t}`, "json"));
      if (!d) return pagina(`<h1>Link expirado ou inválido.</h1><p>Responda o nosso e-mail que a gente resolve.</p>`, RODAPE, true);
      const tipo = url.searchParams.get("tipo") === "descadastrar" ? "descadastrar" : "sem_interesse";
      await guardar(env, t, d, { tipo });
      return pagina(tipo === "descadastrar"
        ? `<h1>Tudo certo, ${esc(d.nome)}.</h1><p>Vocês não vão mais receber os nossos e-mails. Se mudarem de ideia, é só escrever para redacao@africas.com.br.</p>`
        : `<h1>Obrigado pelo retorno, ${esc(d.nome)}.</h1><p>Não vamos mais insistir neste convite. As portas continuam abertas para as pautas de vocês.</p>`, RODAPE, true);
    }

    if (url.pathname === "/" && t) {
      const d = await env.KV.get(`p:${t}`, "json");
      if (d) return formulario(t, d);
    }
    return pagina(`<h1>Parceria Multimídia Preta</h1><p>Este endereço é aberto pelo link que enviamos por e-mail. Dúvidas? Escreva para redacao@africas.com.br.</p>`, RODAPE, true);
  },
};
