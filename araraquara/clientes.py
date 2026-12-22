"""Rodízio de clientes do Araraquara News (ideia do Washington, 22/12/2026).

Algumas vezes por dia lê o último post de cada cliente pela consulta oficial da Meta e guarda imagem, texto e link prontos na
pasta de saída. O workflow publica essa pasta no galho "clientes" do repositório (sempre um commit só: não pesa no GitHub).
O site só mostra o que já está pronto, um cliente por página aberta. Se um cliente falhar, fica o último post guardado dele."""
import hashlib
import io
import json
import os
import re
import sys
from datetime import datetime, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(AQUI), AQUI]
SAIDA = os.environ.get("SAIDA") or "/tmp/clientes"
BASE = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/clientes/"


def frase(legenda, nome):
    """1ª frase útil da legenda, sem hashtag, arroba solta nem emoji repetido, até 110 caracteres."""
    junto = ""
    for linha in (legenda or "").split("\n"):
        t = re.sub(r"#\w+", "", linha)
        t = re.sub(r"[^\w\s.,!?%$:;()/@+ºª°\"'“”-]", "", t)
        t = re.sub(r"\s+", " ", t).strip(" -")
        if len(re.findall(r"[A-Za-zÀ-ÿ]", t)) < 4:
            continue
        junto = f"{junto}{'' if junto[-1] in '.!?:' else '.'} {t}" if junto else t
        if len(junto) >= 40:      # título curto ("Aviso importante") ganha a frase seguinte
            break
    if len(junto) >= 12:
        return junto if len(junto) <= 110 else junto[:110].rsplit(" ", 1)[0].rstrip(",;:- ") + "..."
    return f"Veja a novidade de {nome} no Instagram."


def main():
    import requests
    from PIL import Image
    import comentarios as c
    import comentarios_an as an
    os.makedirs(SAIDA, exist_ok=True)
    try:
        antes = {x["usuario"]: x for x in json.load(open(os.path.join(SAIDA, "clientes.json"), encoding="utf-8"))["clientes"]}
    except Exception:
        antes = {}
    c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
    lista, usados, cheio = [], {"clientes.json"}, False
    for cli in json.load(open(os.path.join(AQUI, "clientes.json"), encoding="utf-8"))["clientes"]:
        if not cli.get("ativo"):
            continue
        u, ficha, d = cli["usuario"], None, None
        try:
            if cheio:
                raise RuntimeError("limite de consultas da Meta: usa o post guardado")
            d = c.meta("GET", c.IG, {"fields": f"business_discovery.username({u}){{name,profile_picture_url,media.limit(3){{caption,media_type,media_url,thumbnail_url,permalink,timestamp}}}}"})["business_discovery"]
            for m in d.get("media", {}).get("data", []):
                url = m.get("thumbnail_url") or (m.get("media_url") if m["media_type"] != "VIDEO" else None)
                if not url:
                    continue
                nome_arq = f"{u}-{hashlib.md5(m['permalink'].encode()).hexdigest()[:8]}.jpg"
                if not os.path.exists(os.path.join(SAIDA, nome_arq)):
                    im = Image.open(io.BytesIO(requests.get(url, timeout=40).content)).convert("RGB")
                    im.thumbnail((720, 900))
                    im.save(os.path.join(SAIDA, nome_arq), "JPEG", quality=80, optimize=True)
                logo = f"{u}-logo.jpg"
                if d.get("profile_picture_url"):
                    im = Image.open(io.BytesIO(requests.get(d["profile_picture_url"], timeout=40).content)).convert("RGB")
                    im.thumbnail((120, 120))
                    im.save(os.path.join(SAIDA, logo), "JPEG", quality=85)
                ficha = {"nome": cli["nome"], "usuario": u, "link": m["permalink"], "perfil": f"https://www.instagram.com/{u}/", "imagem": BASE + nome_arq,
                         "logo": BASE + logo, "texto": frase(m.get("caption"), cli["nome"]), "video": m["media_type"] == "VIDEO", "data": m["timestamp"][:10]}
                break
        except Exception as e:
            cheio = cheio or "request limit" in str(e).lower() or "(#4)" in str(e)      # deixa a cota para as respostas e os posts
            print(f"  {cli['nome']}: não atualizou agora ({str(e)[:90]})")
        ficha = ficha or antes.get(u)
        if ficha:
            ficha.pop("whatsapp", None)
            if cli.get("whatsapp"):      # cliente que prefere receber no WhatsApp (o cartão troca o botão do Instagram)
                ficha["whatsapp"] = cli["whatsapp"]
            lista.append(ficha)
            usados |= {os.path.basename(ficha["imagem"]), os.path.basename(ficha["logo"])}
            print(f"  {ficha['nome']} [{(d.get('name') or '') if d else ''}]: post de {ficha['data']} | {ficha['texto']}")
    if not lista:
        raise SystemExit("Nenhum cliente lido: mantém o que está no ar.")
    for a in os.listdir(SAIDA):      # guarda só o último post de cada um
        if a not in usados and not a.startswith("."):
            os.remove(os.path.join(SAIDA, a))
    json.dump({"atualizado": datetime.now(timezone.utc).isoformat(), "clientes": lista}, open(os.path.join(SAIDA, "clientes.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Rodízio: {len(lista)} clientes, {sum(os.path.getsize(os.path.join(SAIDA, a)) for a in usados) // 1024} KB.")


if __name__ == "__main__":
    main()
