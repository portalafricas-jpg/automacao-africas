// Ponte do Araraquara News: abre só páginas do site da Prefeitura de Araraquara para o robô.
const PERMITIDOS = ["www.araraquara.sp.gov.br", "araraquara.sp.gov.br"];
export default {
  async fetch(request) {
    const alvo = new URL(request.url).searchParams.get("url") || "";
    let u;
    try { u = new URL(alvo); } catch (e) { return new Response("endereço inválido", { status: 400 }); }
    if (!PERMITIDOS.includes(u.hostname)) return new Response("site não permitido", { status: 403 });
    const r = await fetch(u.toString(), { headers: {
      "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
      "Accept-Language": "pt-BR,pt;q=0.9" } });
    return new Response(await r.text(), { status: r.status, headers: { "content-type": r.headers.get("content-type") || "text/html; charset=utf-8" } });
  }
};
