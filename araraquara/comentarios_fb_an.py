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
    import regras_app_an
    C.INSTRUCAO += regras_app_an.REGRAS_AN
    F.main()
