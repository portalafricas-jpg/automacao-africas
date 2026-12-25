"""Respostas aos comentários no FACEBOOK do Araraquara News e do Portal Cidade (16/12/2026).
Mesmo robô do Áfricas (comentarios_fb.py), com as páginas, o link e o tom do Araraquara News e a regra de
falecimento (nunca a causa da morte; velório e sepultamento pelo APP). APP: resposta no comentário com o link
da matéria (sem as lojas: o app do Araraquara News ainda não saiu). Liga/desliga em comentarios-fb-an.json."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import comentarios_fb as F
import comentarios as C
import comentarios_an as AN

PASTA = os.path.dirname(os.path.abspath(__file__))


def ligado():
    try:
        return bool(json.load(open(os.path.join(PASTA, "comentarios-fb-an.json"))).get("ligado"))
    except Exception:
        return False


def paginas():
    u = (os.environ.get("META_USER_TOKEN") or "").strip()
    d = F.requests.get(F.API + "me/accounts" if hasattr(F, "API") else "https://graph.facebook.com/v26.0/me/accounts",
                       timeout=60, params={"access_token": u, "limit": 100,
                                           "fields": "id,name,access_token,instagram_business_account{username}"}).json().get("data", [])
    out = []
    for p in d:
        ig = (p.get("instagram_business_account") or {}).get("username", "").lower()
        if ig == "araraquara_news":
            out.append(("Araraquara News", p["id"], p["access_token"]))
        elif AN.norm(p.get("name")).startswith("portal cidade"):
            out.append(("Portal Cidade", p["id"], p["access_token"]))
    return out


def post_como_materia(p):
    msg = p.get("message") or ""
    links = re.findall(r"https?://(?:www\.)?araraquaranews\.com\.br/\S+", msg)
    return {"titulo": (msg.split("\n")[0] or "Post do Araraquara News")[:200],
            "link": links[0].rstrip(".,)") if links else "", "ig_link": p.get("permalink_url", "")}


def resposta_app(post):
    partes = ["Aqui está! 📲"]
    partes.append(f"Matéria completa: {post['link']}" if post.get("link") else "A matéria está em araraquaranews.com.br")
    partes.append("Siga o Araraquara News para não perder as próximas!")
    return "\n".join(partes)


if __name__ == "__main__":
    F.ligado = ligado
    F.paginas = paginas
    F.post_como_materia = post_como_materia
    F.resposta_app = resposta_app
    F.ARQ_VISTOS = os.path.join(os.path.dirname(PASTA), "cache", "comentarios-fb-an-vistos.json")
    C.INSTRUCAO = C.INSTRUCAO.replace("do Instagram do Áfricas Play, portal de jornalismo negro",
                                      "do Facebook do Araraquara News, portal de notícias de Araraquara e região")
    C.INSTRUCAO += (
        "\nREGRA DE FALECIMENTO (post sobre morte, velório, sepultamento ou nota de pesar): NUNCA responda sobre a causa "
        "da morte (não confirme, não negue, não especule, mesmo que esteja na matéria). Se perguntarem a causa, responda: "
        "'Entendemos sua pergunta, mas a causa do falecimento é uma informação de responsabilidade da família. Para "
        "consultar as informações divulgadas sobre a despedida, escreva APP e enviaremos o link da matéria.' Se "
        "perguntarem velório, sepultamento, enterro ou horário, NÃO dê horário nem endereço: responda 'Para receber as "
        "informações sobre o velório e o sepultamento, escreva APP e enviaremos o link da matéria.' Condolências: "
        "classifique como elogio e responda curto e respeitoso, sem emoji alegre, e termine SEMPRE com o convite: "
        "'Se quiser receber mais informações, digite APP que enviamos para você.' Nada de promessa nem boato.\n"
        "REGRA GERAL DO ARARAQUARA NEWS (aprovada pelo Washington em 25/12/2026): em qualquer comentário de elogio, "
        "agradecimento, opinião ou reação curta (ex.: 'Perfeito', 'Aprovado', 'Boa'), responda com educação e atenção e "
        "convide a pessoa a receber mais informações: 'Digite APP que enviamos mais informações, caso queira.' Use o convite "
        "uma vez só por resposta, de forma natural. Quando a pessoa só recusar ('não, muito obrigado'), responda curto e "
        "cordial, sem convite. Se a pessoa perguntar o que aconteceu (ex.: 'o que aconteceu?', 'nossa, que novo'), NÃO invente "
        "nem especule a causa: diga que, por enquanto, a informação divulgada é sobre o velório e a despedida, e convide: "
        "'Digite APP que enviamos as informações divulgadas, caso queira.'")
    F.main()
