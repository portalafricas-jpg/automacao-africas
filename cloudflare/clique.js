// Araraquara News: clique no botão "Fale no WhatsApp" do rodízio de clientes (22/12/2026, pedido do Washington).
// Grava o clique no KV e leva a pessoa direto ao WhatsApp do cliente. O robô araraquara/cliques_an.py lê o KV e manda o aviso por e-mail.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const w = (url.searchParams.get("w") || "").replace(/\D/g, "");
    if (!/^\d{10,15}$/.test(w)) return new Response("Link inválido.", { status: 400 });
    const texto = (url.searchParams.get("t") || "").slice(0, 600);
    const registro = {
      cliente: (url.searchParams.get("c") || "").slice(0, 120),
      usuario: (url.searchParams.get("u") || "").replace(/[^\w.]/g, "").slice(0, 60),
      post: (url.searchParams.get("p") || "").slice(0, 300),
      whatsapp: w,
      quando: new Date().toISOString(),
    };
    try {
      await env.KV.put(`clique:${registro.quando}:${crypto.randomUUID().slice(0, 8)}`, JSON.stringify(registro));
    } catch (e) {
      // se o registro falhar, a pessoa chega ao WhatsApp do mesmo jeito
    }
    return Response.redirect(`https://wa.me/${w}?text=${encodeURIComponent(texto)}`, 302);
  },
};
